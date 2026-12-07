import json
T1 = {
"t1_tiktok": "Paper trade: ES long from 7,300.50, out at 7,313.50. Asia barely moved, price left 7,300 and never came back. Define your risk. Plan it or chase it?\n\n#definedrisktrading #esfutures #papertrading #futurestrading",
"t1_instagram": "Early morning ES paper trade: long 2 from 7,300.50, out at 7,313.50 for 13 points a contract.\n\nThe setup started the night before. Asia session had little movement. Price fell away from the 7,300 area and never returned, so I built my entry off that level and placed the order around 11 PM.\n\nThe chart at the start is that Asia range.\n\nDefine your risk.\n\nWould you rather set the order overnight or wait and watch?\n\n#MyHobbyismyFREEDOM #definedrisktrading #ESfutures #papertrading",
"t1_facebook": "Paper trade from this morning on ES. Long 2 contracts at 7,300.50, closed at 7,313.50.\n\nThe plan came together around 11 PM. Asia was quiet, and once price dropped away from that level and never came back, I set my entry from it and let the order sit overnight. The opening image is the Asia range I worked from.\n\nDefine your risk.\n\nDo you place entries ahead of time, or only when you're watching the chart?",
"t1_youtube": "Asia barely moved and price never returned to the level it left, so this long filled at 7,300.50 and closed at 7,313.50 from an order placed around 11 PM. Night order or live entry, which do you prefer?\n\nEducation only. Not financial advice.\n\n#shorts #esfutures #papertrading",
"t1_personal": "Set this one around 11 PM off a quiet Asia range. Paper trade, closed 13 pts up early this morning. Would you trust a night order?\n\n#MyHobbyismyFREEDOM #ES #papertrading",
}
T2 = {
"t2_tiktok": "Paper trade: ES long 7,300 again, stop 3.5 pts. Price retested my last entry and held. Out 1 at 7,309.25, 1 at 7,306.75. Buy the retest or skip?\n\n#definedrisktrading #esfutures #papertrading #riskmanagement",
"t2_instagram": "Second ES paper trade of the early morning. Price came back to my previous entry at 7,300 and held, so I went long 2 there.\n\nStop 3.5 points under at 7,296.50. I raised it twice as price moved, sold 1 at 7,309.25, and the last contract went out at 7,306.75 on the raised stop.\n\nDefine your risk.\n\nWhen price revisits your entry, do you buy it again or stay out?\n\n#MyHobbyismyFREEDOM #definedrisktrading #ESfutures #riskmanagement",
"t2_facebook": "Round two this morning on ES, still on paper. My first entry level got tested again and price held it, so I bought 2 contracts at 7,300.00 with a 3.5 point hard stop at 7,296.50.\n\nAs it worked higher I moved the stop up two times. One contract came off at 7,309.25 and the second closed at 7,306.75 when price pulled back into the raised stop.\n\nDefine your risk.\n\nWould you have taken profit on both at 7,309.25 or kept one running like this?",
"t2_youtube": "Price revisited the earlier entry and held, so this long from 7,300 went in with a 3.5 point stop that moved up twice before exits at 7,309.25 and 7,306.75. Retest buy or skip, what's your call?\n\nEducation only. Not financial advice.\n\n#shorts #esfutures #daytrading",
"t2_personal": "Price came back to where I bought earlier and it held. Took it again on paper, stop moved up twice. Would you buy the retest?\n\n#MyHobbyismyFREEDOM #ES #daytrading",
}
TITLES={"t1":"ES Paper Trade: Entry Set the Night Before","t2":"Retest of My Entry Held: ES Paper Trade"}
allc={**T1,**T2}
json.dump(allc,open('all.json','w'),indent=1)
strip={k:v.replace("Education only. Not financial advice.","").replace("Define your risk.","") for k,v in allc.items()}
json.dump(strip,open('stripped.json','w'),indent=1)
import re
for k,v in allc.items():
    body=v.split('\n\n#')[0]
    tags=re.findall(r'#\w+',v)
    bad=[w for w in ['just','actually','really','simply','truly','genuinely','—','link in bio','comment','tag ','AMD','CRT','NY session','no stop'] if w.lower() in v.lower()]
    print(k,len(body),len(tags),bad, body.rstrip().endswith('?') or '?' in body.split('\n\n')[-1] if 'youtube' not in k else '')
for k,t in TITLES.items(): print(k,len(t),t)
