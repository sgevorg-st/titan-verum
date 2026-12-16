# F0 · Experiences (Now): personas x surfaces, Atlas + TitanLens. Prints the SVG embedded in brain/st-product/f0-experiences.md.
o=[]; T='#/brain/st-tech/'; P='#/brain/st-product/'
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
COLS=['Atlas · web app','Atlas · Enterprise Hub','Mobile · voice','TitanLens app','Email · Slack']
ROWS=[('Owner',['one company']),('Office roles',['manager · CSR · dispatch','AR · marketing · sales']),('Field roles',['technician · maintenance','foreman · PM']),('Multi-company owner',['Enterprise Hub']),('Aspire user',['Aspire org'])]
X0,CW,G,Y0,RH=160,160,8,40,74
R='assistants-registry@42f827a assistants/'
TL='titan-lens@3f06ab1 '
V='voice-interaction-service@03420f9 README.md; assist-interaction-shared-iac@d39094b .iac/kubernetes/environments/prod/stamps/westus2-01/vis/'
M='mobile-atlas-app@04d1f93 eas.json (store submission is a stub)'
C={ # (row,col): (status, line1, line2, href, source)
 (0,0):('live','12 shared assistants','CoS: TitanBot (flag)',P+'f1-atlas',R+'titanbot.yaml, agentos_owner.yaml, ose_support_bot.yaml'),
 (0,2):('deployed','voice (VIS) in prod','client: Field Mobile App',T+'glossary#vis',V),
 (0,3):('live','dashboards · chat · insights','granted per tenant by admin',P+'f1-titanlens',TL+'src/lib/auth/scope.ts; .iac/environments.yaml wus2-st01'),
 (0,4):('live','scheduled reports · digests','alerts · Atlas email reply',P+'f2-titanlens-email',TL+'src/lib/email/send-report.ts, send-digest.ts, send-atlas-reply.ts'),
 (1,0):('live','12 shared assistants','+ agentos role (cohort)',P+'f1-atlas',R+'agentos_office_manager.yaml, agentos_dispatcher.yaml, capacity_rule_builder_assistant.yaml'),
 (1,3):('live','dashboards · chat · insights','granted per tenant by admin',P+'f1-titanlens',TL+'src/lib/auth/scope.ts'),
 (1,4):('live','scheduled reports · digests','alerts · Atlas email reply',P+'f2-titanlens-email',TL+'src/lib/email/'),
 (2,0):('cohort','agentos role assistants','demo cohorts only',P+'f1-atlas',R+'agentos_field_technician.yaml (flag agent-os-demo-service-technician); field_assist_*.yaml (prod off)'),
 (2,2):('deployed','voice (VIS) in prod','Atlas app: not in stores',T+'glossary#vis',V+'; '+M),
 (3,1):('live','support · capacity · CCPro','+ agentos roles (cohort)',P+'f1-atlas',R+'ccpro_manager_assistant.yaml, ose_support_bot.yaml (supportedApplications enterpriseHub)'),
 (4,3):('live','dashboards · chat · insights','Aspire stamp · admin-granted',P+'f1-titanlens',TL+'.iac/environments.yaml wus2-asp01'),
 (4,4):('live','scheduled reports · digests','same delivery code',P+'f2-titanlens-email',TL+'src/lib/delivery/'),
}
H=Y0+len(ROWS)*(RH+G)+40
o.append(f'<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {H}" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="12">')
o.append('<style>.live{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.5}.cohort{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.4;stroke-dasharray:5 3}.deployed{fill:#f4f4f4;stroke:#777;stroke-width:1.3;stroke-dasharray:2 3}.none{fill:none;stroke:#e3e3e3;stroke-width:1}.user{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.3}.t{fill:#111}.s{fill:#666;font-size:10.5}.h{font-weight:700;font-size:12;fill:#444}</style>')
for c,name in enumerate(COLS):
    o.append(f'<text class="h" x="{X0+c*(CW+G)+CW/2}" y="26" text-anchor="middle">{esc(name)}</text>')
for r,(name,sub) in enumerate(ROWS):
    y=Y0+r*(RH+G)
    o.append(f'<g><rect class="user" x="10" y="{y}" width="140" height="{RH}" rx="8"/><text class="t" x="80" y="{y+RH/2-3}" text-anchor="middle" font-weight="600">{esc(name)}</text>'+''.join(f'<text class="s" x="80" y="{y+RH/2+12+13*i}" text-anchor="middle">{esc(t)}</text>' for i,t in enumerate(sub))+'</g>')
    for c in range(len(COLS)):
        x=X0+c*(CW+G)
        if (r,c) not in C:
            o.append(f'<rect class="none" x="{x}" y="{y}" width="{CW}" height="{RH}" rx="8"/>'); continue
        st,l1,l2,href,src=C[(r,c)]
        s=f'<title>{esc(src)}</title><rect class="{st}" x="{x}" y="{y}" width="{CW}" height="{RH}" rx="8"/><text class="t" x="{x+CW/2}" y="{y+RH/2-4}" text-anchor="middle">{esc(l1)}</text><text class="s" x="{x+CW/2}" y="{y+RH/2+12}" text-anchor="middle">{esc(l2)}</text>'
        o.append(f'<a href="{href}">{s}</a>')
o.append(f'<text class="s" x="10" y="{H-14}">Blue = live · Dashed = flag cohort · Dotted = deployed, reach not traced · Empty = nothing here · Click a cell for its features · Hover for source</text>')
o.append('</svg></div>')
print(''.join(o))
