import json
D={
"lf1":'This ES paper trade, recorded on my phone and played back at normal speed. Two contracts filled at 7,300.50 and I took them off at 7,313.50.\n\nThe plan came from the night before. Overnight Asia stayed quiet, then price dropped from 7,300 and did not trade back there, so that price became my entry. The buy order went in near 11 PM. The first few seconds show the Asia range I marked.\n\nPaper trade. Some app screens were removed for privacy, which is why the replay skips in places.\n\nDo you set orders before you sleep, or only trade what you see live?\n\nEducation only. Not financial advice.\n\n#esfutures #papertrading #daytrading',
"lf2":'Trade two from my phone screen, no speed-up. ES pulled back into the 7,300 level I bought earlier, it held, and I bought 2 there. Hard stop 3.5 points below the fill, at 7,296.50.\n\nI moved that stop higher two times while the trade worked. First exit 7,309.25, second exit 7,306.75 when price dipped into the trailed stop.\n\nPaper trade. Order tickets, menus and the account panel were taken out, so the timeline jumps a little.\n\nIf a level you already traded gets retested and holds, would you buy it a second time?\n\nEducation only. Not financial advice.\n\n#esfutures #papertrading #riskmanagement',
}
json.dump(D,open('lfdesc.json','w'),indent=1)
allc=json.load(open('all.json')); allc.update(D)
s={k:v.replace("Education only. Not financial advice.","").replace("Define your risk.","") for k,v in allc.items()}
json.dump(s,open('lf_strip.json','w'),indent=1)
for k,v in D.items():
    bad=[w for w in [' just ','actually','really','simply','truly','genuinely','—','link in bio','comment','tag ','AMD','CRT'] if w.lower() in v.lower()]
    print(k,len(v),bad)
