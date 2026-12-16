import json,re,sys
d=json.load(open('meta.json'))
good=r'foley|footstep|step|walk|cloth|rustl|paper|book|page|glass|metal|wood|door|key|whoosh|swish|swoosh|woosh|transition|pop|click|button|ui|blip|impact|thud|hit|punch|fall|drop|car|vehicle|truck|engine|horn|brake|traffic|construct|drill|hammer|saw|tool|workshop|kitchen|cook|dish|cutlery|water|splash|pour|drip|rain|tap|liquid|bubble|crowd|cheer|laugh|applause|walla|gasp|people|animal|dog|cat|bird|cow|horse|sheep|chicken|insect|frog|weather|wind|thunder|storm|ambien|atmos|room|city|street|urban|restaurant|cafe|office|nature|forest|ocean|sea|underwater|hospital|night|magic|sparkle|glow|chime|shimmer|bell|heart|breath|zipper|bag|coin|money|cash|phone|typing|keyboard|camera|shutter|clock|tick|switch|machine|elevator|train|bus|siren|ambulance|fire|crackl|campfire|wave|beach|river|stream|grab|pickup|hand|plastic|box|cardboard|bottle|cup|can|squeak|creak|sliding|drawer|cabinet|chair|table'
bad=r'8.?bit|chip|retro|16bit|sci.?fi|laser|space|blaster|gun|shot|sword|weapon|monster|zombie|music|song|loop.*music|voice|vocal|grunt|hurt|death|scream|spell|game.?over|level.?up|jingle|synth|arcade|robot|alien|horror|creature|dragon|orc|goblin|demon|ghost|bpm|drums|instrument|flute|medieval|guitar|piano|melod|8bit'
sel=[];rej=[]
for x in d:
    if 'CC0' not in x['licenses'] or not x['files']: continue
    txt=(x['path']+' '+x['title']+' '+' '.join(x['tags'])).lower()
    g=len(set(re.findall(good,txt))); b=len(set(re.findall(bad,txt)))
    sz=sum(int(s) for f,s in x['files'])
    x['size']=sz; x['g']=g; x['b']=b
    if g>=1 and b==0 and sz<600e6: sel.append(x)
    elif g>=3 and b<=1 and sz<300e6: sel.append(x)
    else: rej.append(x)
print(len(sel), sum(x['size'] for x in sel)/1e9)
json.dump(sel,open('sel.json','w'))
for x in sorted(sel,key=lambda x:-x['size'])[:40]: print(round(x['size']/1e6),x['path'],x['tags'][:5])
# force kenney foley/ui packs
keep={'/content/50-rpg-sound-effects','/content/51-ui-sound-effects-buttons-switches-and-clicks','/content/54-casino-sound-effects-cards-dice-chips','/content/interface-sounds'}
paths={x['path'] for x in sel}
for x in d:
    if x['path'] in keep and x['path'] not in paths: x['size']=sum(int(s) for f,s in x['files']); sel.append(x)
json.dump(sel,open('sel.json','w')); print('final',len(sel), sum(x['size'] for x in sel)/1e9)
