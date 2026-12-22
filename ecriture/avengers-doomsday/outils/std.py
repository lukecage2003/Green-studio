d='/tmp/claude-0/s/561562004641/scratchpad/remix/'
s=open(d+'full.html').read(); std=open(d+'std.html').read()
i=std.index('<style>'); j=std.index('</style>'); a=s.index('<style>'); b=s.index('</style>')
open(d+'std.html','w').write(s[:a]+std[i:j]+s[b:])
