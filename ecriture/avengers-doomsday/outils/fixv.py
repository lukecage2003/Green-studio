p='/tmp/claude-0/s/561562004641/scratchpad/remix/scenario.html'
s=open(p).read()
a='<span class="n">Victor</span>Depuis plus longtemps que toi.</div>'
assert s.count(a)==1
s=s.replace(a,"<span class=\"n\">Victor</span>Ce qui m'étonne, c'est que tu aies mis si longtemps à le remarquer.</div>")
open(p,'w').write(s)
d='/tmp/claude-0/s/561562004641/scratchpad/remix/'
