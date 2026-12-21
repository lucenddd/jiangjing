# -*- coding: utf-8 -*-
"""Kivy/mobile adapter for the original V18.2 rule engine.
The worker thread runs original game logic; Kivy UI thread owns all widgets.
"""
import random
import threading
import time
import traceback
from rules_v18 import *

class Stopped(Exception):
    pass

class NoopSound:
    def __init__(self, bridge): self.bridge=bridge
    def play(self, name):
        if self.bridge: self.bridge.publish({'kind':'sfx','name':name})

class NoopWidget:
    def config(self, **kwargs): pass

class NoopArtwork:
    def photo(self, role=None, size=48): return None

class MobileStage:
    def __init__(self, game): self.game=game
    def begin_turn(self,p,r): self.game._publish_focus(p)
    def show_arrival(self,p,location):
        self.game.bridge.publish({'kind':'arrival','player':p.name,'role':p.role,'location':location})
    def show_result(self,winner): pass

class MobileGame(MobileRules):
    """Full V18.2 rules, AI, unique cards and settlements; touchscreen bridge."""
    def __init__(self, bridge, player_settings):
        self.bridge=bridge
        self.players=[]
        self.used_unique_cards=set()
        self.card_cooldowns={}
        self.weather_change_context=None
        self.last_weather_change_round=-1
        self.single_challenge=bool(player_settings.get('solo'))
        self.human_player=None
        self.ai_speed='标准'
        self._roll_for_bot=False
        self.weather='阴'
        self.round=1
        self.game_over=False
        self.winner=None
        self.allied_pairs=set()
        self.last_item_effect='暂无道具使用记录'
        self.focus_player=None
        self._battle_action_notes=[]
        self._settle_notes=[]
        self._turn_logging=False
        self._turn_log_lines=[]
        self._calculation_lines=[]
        self._turn_before={}
        self.last_settlement=None
        self.stop_event=threading.Event()
        self.stage=MobileStage(self)
        self.artwork=NoopArtwork()
        self.turn_avatar=NoopWidget()
        self.turn_label=NoopWidget()
        self.audio=NoopSound(bridge)
        self.logs=[]
        Player._next_id=100
        chosen_roles=list(player_settings.get('roles',[]))
        if not chosen_roles:chosen_roles=['团子']
        if self.single_challenge:
            role=chosen_roles[0]
            p=Player('你',role)
            self.players=[p]
            self.human_player=p
            faction=ROLE_PROFILES[role]['faction']
            for fac,options in FACTION_ROLES.items():
                if fac==faction:continue
                botrole=random.choice(options)
                bot=Player(BOT_IDENTITIES[fac][0],botrole,True)
                self.players.append(bot)
            for p in self.players:
                if p.is_bot:p.brain=BotBrain(self,p)
        else:
            for i,role in enumerate(chosen_roles):self.players.append(Player(f'玩家{i+1}',role))
        self.log('=== 江帆烟屿 V18.2 · 手机游戏 ===')
        self.log('沿用原版 50 张卡牌及角色技能；胜利条件为 120 金币。')

    def _ensure_running(self):
        if self.stop_event.is_set():raise Stopped()

    def _publish_focus(self,p):
        self.bridge.publish({'kind':'focus','name':p.name,'role':p.role,'round':self.round,'bot':p.is_bot})
    def _refresh_goal(self):pass
    def _start_focus_animation(self):pass
    def update_display(self):
        self.bridge.publish({'kind':'state','data':self.snapshot()})
    def snapshot(self):
        return {'round':self.round,'weather':self.weather,'focus':getattr(self.focus_player,'id',None),
                'players':[{'id':p.id,'name':p.name,'role':p.role,'faction':ROLE_PROFILES[p.role]['faction'],
                            'coins':p.coins,'stamina':p.stamina,'max_stamina':p.max_stamina,
                            'location':p.location_id,'cards':list(p.hand_cards),
                            'yuan':p.has_yuan,'drunk':p.drunk,'ally':p.ally_id,
                            'alive':p.alive,'bot':p.is_bot} for p in self.players]}
    def show_status(self,title,subtitle='',dice=None):
        self.bridge.publish({'kind':'status','title':str(title),'subtitle':str(subtitle),'dice':dice})
    def feedback(self,msg):
        self.bridge.publish({'kind':'toast','message':str(msg)})
    def log(self,msg):
        msg=str(msg)
        self.logs.append(msg)
        if len(self.logs)>450:self.logs=self.logs[-350:]
        if self._turn_logging:
            self._turn_log_lines.append(msg)
        self.bridge.publish({'kind':'log','text':msg})
    def _push_ai_event(self,msg):self.log(msg)
    def _announce_bot(self,p,action,reason,context=''):
        self.log(f'🤖 {p.name}：{action}。{reason}')
    def _ai_delay(self,ms):
        if not self.stop_event.is_set():time.sleep(min(.6,max(0,ms/1000*.28)))

    def wait_for_choice(self,prompt, options, actor=None, context=None):
        self._ensure_running()
        actor=actor if actor is not None else self.focus_player
        opts=[(str(k),str(v)) for k,v in options]
        if not opts:return None
        if self.single_challenge and actor is not None and actor.is_bot:
            chosen,why=actor.brain.decide_choice(prompt,opts,context)
            self._announce_bot(actor,dict(opts).get(chosen,chosen),why,prompt)
            self._ai_delay(120)
            return chosen
        answer=self.bridge.request({'kind':'choice','prompt':str(prompt),'options':opts,'actor':getattr(actor,'name','')})
        self._ensure_running()
        return answer if answer in [k for k,v in opts] else opts[0][0]

    def wait_for_yes_no(self,prompt,actor=None,context=None):
        return self.wait_for_choice(prompt,[('y','是'),('n','否')],actor=actor,context=context)=='y'

    def wait_for_card_choice(self,prompt,card_ids,values=None,allow_none=False,header=None,actor=None,context=None):
        self._ensure_running()
        card_ids=list(card_ids)
        if not card_ids:return None
        values=list(values) if values is not None else [str(x) for x in card_ids]
        actor=actor if actor is not None else self.focus_player
        if self.single_challenge and actor is not None and actor.is_bot:
            chosen,reason=actor.brain.decide_card(prompt,card_ids,allow_none=allow_none,context=context)
            if chosen is None:
                self._announce_bot(actor,'保留卡牌 / 暂不出牌',reason,prompt)
                return 'none' if allow_none else values[0]
            idx=card_ids.index(chosen)
            self._announce_bot(actor,CARD_DB[chosen]['name'],reason,prompt)
            return values[idx]
        options=[{'id':str(value),'card':int(cid),'name':CARD_DB[int(cid)]['name'],
                  'desc':CARD_DB[int(cid)]['desc'], 'rarity':CARD_DB[int(cid)]['rarity']}
                 for cid,value in zip(card_ids,values)]
        chosen=self.bridge.request({'kind':'cards','prompt':str(header or prompt),'options':options,
                                    'allow_none':bool(allow_none),'actor':getattr(actor,'name','')})
        self._ensure_running()
        return chosen if chosen in values or chosen=='none' else values[0]

    def _show_3d_roll(self,count,title,subtitle,labels,result_factory):
        self._ensure_running()
        auto=bool(self.single_challenge and (self._roll_for_bot or
                   (self.focus_player and self.focus_player.is_bot)))
        # Human actually starts the die roll with a physical button press.
        if not auto:
            self.bridge.request({'kind':'dice_ready','title':title,'subtitle':subtitle,
                                 'labels':list(labels or []),'count':count})
        values=list(result_factory())
        if any(v<1 or v>6 for v in values):raise ValueError('骰点必须在1到6之间')
        self.bridge.request({'kind':'dice_result','title':title,'subtitle':subtitle,
                             'labels':list(labels or []),'values':values,'auto':auto,
                             'role':getattr(self.focus_player,'role','团子')})
        self.show_status(title,'骰子结果：'+'、'.join(str(v) for v in values),dice=values)
        return values

    def roll_dice(self,count=1,title='🎲 投掷骰子',subtitle='',labels=None,owners=None,allow_903=True,adjust=None):
        owner_list=list(owners) if owners else []
        def actually_roll():
            results=[roll() for _ in range(count)]
            if adjust:
                results=[int(adjust(i,val,owner_list[i] if i<len(owner_list) else None))
                         for i,val in enumerate(results)]
            for i in range(min(count,len(owner_list))):
                owner=owner_list[i]
                is_move=('回合投骰' in title or '熬夜再投' in title or '移动骰' in title)
                if not is_move and owner is self.focus_player and getattr(owner,'mingding_active',False):
                    results[i]=6
            return results
        old=self._roll_for_bot
        self._roll_for_bot=bool(self.single_challenge and owner_list and
                                 all(o is not None and o.is_bot for o in owner_list))
        try: results=self._show_3d_roll(count,title,subtitle,labels,actually_roll)
        finally:self._roll_for_bot=old
        if allow_903:return self._maybe_reroll_with_903(results,owner_list,title,subtitle,labels,adjust)
        return results

    def _play_roll_animation(self,results,title,subtitle,labels):
        return self._show_3d_roll(len(results),title,subtitle,labels,lambda:list(results))

    def _open_settlement(self,receipt):
        if not receipt:return
        title,summary,detail=receipt
        self.bridge.request({'kind':'receipt','title':title,'summary':summary,'detail':detail})

    def play_pack_opening_animation(self,player,pack_key,card_ids):
        self.bridge.publish({'kind':'toast','message':f'开启{RARITY_NAME[pack_key]}卡包，展示 {len(card_ids)} 张候选卡牌'})

    def end_game(self):
        winner=self.winner
        msg=(f'🏆 {winner.name}（{winner.role}）获胜！金币 {winner.coins}'
             if winner else '对局结束，无获胜者')
        self.log(msg)
        self.audio.play('win' if winner is self.human_player else 'lose')
        self.bridge.publish({'kind':'end','message':msg,'winner':getattr(winner,'name',None)})

    def start(self):
        try:
            self._deal_starter_cards()
            self.update_display()
            self.run_game_loop()
        except Stopped:
            pass
        except Exception:
            err=traceback.format_exc()
            self.bridge.publish({'kind':'error','message':err})
            self.log(err)
        finally:
            self.bridge.publish({'kind':'finished'})

class MobileBridge:
    def __init__(self):
        self.handler=None
        self.lock=threading.Lock()
        self.pending=None
    def publish(self,event):
        from kivy.clock import Clock
        if self.handler: Clock.schedule_once(lambda dt,e=event:self.handler(e),0)
    def request(self,event):
        done=threading.Event()
        pending={'done':done,'value':None}
        with self.lock:self.pending=pending
        self.publish(event)
        while not done.wait(.1):
            # UI may navigate away; no background runaway.
            if getattr(self,'shutdown',False):raise Stopped()
        return pending['value']
    def respond(self,value):
        with self.lock:
            p=self.pending
            self.pending=None
        if p:
            p['value']=value
            p['done'].set()
    def cancel(self):
        self.shutdown=True
        self.respond(None)
