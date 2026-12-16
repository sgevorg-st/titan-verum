# F2 · Journeys: one user journey end to end as a swimlane. Lanes = who does the step; numbered boxes left → right.
# Each box: click → tech page, hover → repo@commit source.
#   python3 jobs/product-map/f2.py email|ask
import sys
T='#/brain/st-tech/'
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

def swimlane(lanes, steps, cols, note='', W=1100):
    """lanes: [(name, sub, cls)]; steps: [(n, lane, col, title, sub, href, src)]; consecutive numbers are joined."""
    LW=150; LH=78; Y0=10; X0=LW+20; CW=(W-X0-10)/cols; BW=CW-26; BH=54
    H=Y0+len(lanes)*LH+(30 if note else 8)
    o=[f'<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="12">',
       '<defs><marker id="arj" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs>',
       '<style>.lane{fill:#fafafa;stroke:#e2e2e2}.lane2{fill:#fff;stroke:#e2e2e2}.lt{font-weight:700;fill:#333}.user{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.3}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.5}.box{fill:#fff;stroke:#444;stroke-width:1.2}.plat{fill:#f4f4f4;stroke:#888;stroke-dasharray:4 3}.t{fill:#111;font-weight:600}.s{fill:#666;font-size:10.5}.num{fill:#d9480f;font-weight:700;font-size:12}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#arj)}</style>']
    for i,(name,sub,_) in enumerate(lanes):
        y=Y0+i*LH
        o.append(f'<rect class="{"lane" if i%2==0 else "lane2"}" x="10" y="{y}" width="{W-20}" height="{LH}"/><text class="lt" x="20" y="{y+LH/2-2}">{esc(name)}</text><text class="s" x="20" y="{y+LH/2+13}">{esc(sub)}</text>')
    pos={}
    for n,lane,col,title,sub,href,src in steps:
        x=X0+col*CW+13; y=Y0+lane*LH+(LH-BH)/2; pos[n]=(x,y); cls=lanes[lane][2]
        a=f'<a href="{href}">' if href else '<g>'
        o.append(f'{a}<title>{esc(src)}</title><rect class="{cls}" x="{x:.0f}" y="{y:.0f}" width="{BW:.0f}" height="{BH}" rx="7"/>'
                 f'<text class="num" x="{x+8:.0f}" y="{y+16:.0f}">{n}</text>'
                 f'<text class="t" x="{x+BW/2+6:.0f}" y="{y+22:.0f}" text-anchor="middle">{esc(title)}</text>'
                 f'<text class="s" x="{x+BW/2:.0f}" y="{y+39:.0f}" text-anchor="middle">{esc(sub)}</text>{"</a>" if href else "</g>"}')
    ns=sorted(pos)
    for a,b in zip(ns,ns[1:]):
        (x1,y1),(x2,y2)=pos[a],pos[b]
        if abs(y1-y2)<1: d=f'M{x1+BW:.0f},{y1+BH/2:.0f} H{x2-2:.0f}'
        elif x2>x1+BW: d=f'M{x1+BW:.0f},{y1+BH/2:.0f} H{(x1+BW+x2)/2:.0f} V{y2+BH/2:.0f} H{x2-2:.0f}'
        else:
            down=y2>y1; d=f'M{x1+BW/2:.0f},{y1+(BH if down else 0):.0f} V{y2+(-2 if down else BH+2):.0f}'
        o.append(f'<path class="ln" d="{d}"/>')
    if note: o.append(f'<text class="s" x="20" y="{H-10}">{esc(note)}</text>')
    o.append('</svg></div>'); return ''.join(o)

TL='titan-lens@87ee57e '; D=T+'l3-titanlens-delivery'
EMAIL_LANES=[('Person','sets it up · gets it','user'),('TitanLens app','UI and API','box'),('Background jobs','cron tick · worker','box'),('Data and send','Snowflake · providers','plat')]
EMAIL=[
 (1,0,0,'Subscribe','revenue book, Mondays',T+'l3-titanlens',TL+'src/app/(app)/subscriptions/page.tsx; src/app/api/subscriptions/route.ts'),
 (2,1,0,'Save subscription','with nextRunAt',D,TL+'src/app/api/subscriptions/route.ts; prisma/schema.prisma model Subscription'),
 (3,2,1,'Sweep due ones','every 15 min · one pod each',D,TL+'src/app/api/cron/subscription-delivery/route.ts (FOR UPDATE SKIP LOCKED)'),
 (4,2,2,'Who may see what','recipients grouped by access',D,TL+'src/lib/delivery/resolve.ts planRecipients; recipient-access.ts resolveRecipientAccess'),
 (5,3,2,'Run the queries','scoped to each group',D,TL+'src/lib/subscriptions/render.ts renderTarget; src/lib/ai/agent/query-executor.ts'),
 (6,2,3,'Write the email','file · View · opt-out',D,TL+'src/lib/email/send-report.ts queueReportEmail (viewUrl); notification-footer.ts'),
 (7,3,3,'Outbox → provider','org’s email provider',D,TL+'src/lib/email/outbox.ts; drain.ts; providers.ts'),
 (8,0,4,'Reads it','opens View · or unsubscribes',D,TL+'src/app/api/email/unsubscribe/route.ts; src/lib/email/unsubscribe-token.ts'),
]

if __name__=='__main__':
    which=sys.argv[1] if len(sys.argv)>1 else 'email'
    if which=='email': print(swimlane(EMAIL_LANES, EMAIL, 5, 'Numbers = order · Click a step for its tech · Hover for source'))
    else:
        from f2_atlas import ASK_LANES, ASK, COLS
        print(swimlane(ASK_LANES, ASK, COLS, 'Numbers = order · Click a step for its tech · Hover for source', W=1300))
