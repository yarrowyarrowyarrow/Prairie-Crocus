"""What the present card machinery gives each reviewed woody plant, by the
formulas in 15b-anchors.js, 15c-woodybloom.js, 15d-woodyfruit.js, 15h-clusters.js.
Arithmetic only: reads the brief and the catalogue file, writes nothing."""
import json, math, sys
ROOT='/home/user/Prairie-Crocus'
brief=json.load(open('/tmp/claude-0/s/546886672340/scratchpad/wfw/brief.json'))['woody_plants_on_the_list']
rows={r['scientific_name']:r for r in json.load(open(ROOT+'/data/plants_master.json',encoding='utf-8'))}
LONG={'raceme','spike','panicle','whorl'}
ARCH=['solitary','raceme','spike','panicle','corymb','umbel','head','cyme','whorl']
PER_M2=14; BLOOM_MAX=500; GAIN_MAX=1.5
FR_PER=14; FR_MAX=400; FR_HELD=0.6; FR_GAIN=1.4; FR_GAIN_MAX=1.8
FR_SIZE={'berry':0.035,'pome':0.05,'hip':0.055,'strig':0.07,'raceme':0.1,'cherry':0.06,'flat_cluster':0.09,'aggregate':0.025,'strawberry':0.025}
HANG={'populus','betula','alnus','corylus'}
def gain(pt,h):
    if pt=='vine': return 1.8
    if pt not in('tree','shrub'): return 1
    return max(1,min(2.5,1+(h-1.5)/3))
def csize(arch,d,n):
    if arch in('solitary','head'): return d
    if arch in LONG: return max(d*2.2, d*n**0.8*0.55)
    return max(d*1.6, d*math.sqrt(n)*(1.3 if arch=='cyme' else 1.15))
def share(s): return max(0.06,min(1,round(s*16)/16))
def cflorets(arch,sh,has,most):
    if arch in('solitary','head'): return 1
    want=(0.42 if arch in LONG else 0.5)/(sh*sh)
    return max(3,min(most,max(1,round(has or most)),round(want)))
def body(r):
    pt=r['plant_type']
    if pt=='tree': return 'crown' if (r.get('crown_shape') in('conical','spire','oval','rounded','irregular') and r.get('limb_habit') in('ascending','spreading','drooping') and r.get('crown_clear') not in(None,'') and int(r.get('woody_stems') or 0)) else 'baked tree'
    if pt=='vine': return 'vine (read)' if r.get('leaf_data_source') in('photo','flora','measured') else 'vine'
    f={'multi_stem':'clump','suckering':'thicket','arching':'arching','prostrate':'mat'}.get(r.get('branching'))
    return 'woody/'+f if f and int(r.get('woody_stems') or 0) else 'baked shrub'
only=set(sys.argv[1:])
for e in brief:
    if not e.get('owner_reviewed') and not only: continue
    if only and e['scientific_name'] not in only: continue
    r=rows[e['scientific_name']]; pt=r['plant_type']
    H=e['grown_height_m']; W=e['grown_width_m']
    rr=max(0.15,W/2); h=max(0.2,H)
    surf=math.pi*rr*(rr+2*h)*0.7
    print('==',e['scientific_name'],'|',e['common_name'],'|',pt,'| body',body(r),'| H',H,'W',W,'| crown shell %.1f m2'%surf)
    arch=r.get('flower_arch') or ''
    if arch and r.get('flower_color'):
        a=arch if arch in ARCH else 'cyme'
        petals=5 if r.get('petal_count') is None else r['petal_count']
        d=max(0.15,min(20,r.get('flower_diameter_cm') or 2))/100
        n=max(1,r.get('florets_per_head') or 1)
        cap=9 if pt in('tree','shrub') else 0.45*max(0.1,H)
        nat=min(csize(a,d,n),cap)
        g=gain(pt,H); tree=(body(r)=='crown' or pt=='vine')
        reach=nat*(g if tree else min(GAIN_MAX,g))
        cards=min(BLOOM_MAX,max(8,r.get('flowering_stems') or 0,round(surf*PER_M2)))
        sh=share(d/nat)
        has=max(1,min(140,round(r.get('florets_per_head') or 140)))
        nearN=[cflorets(a,sh,has,m) for m in(30,48)]
        full=cflorets(a,sh,has,10**6)
        fg=[min(2.2,math.sqrt(max(1,full/k))) for k in nearN]
        catkin = petals<3 and (r.get('petal_shape')!='tubular')
        genus=e['scientific_name'].split()[0].lower()
        hang = body(r)=='crown' and genus in HANG and petals<3 and a=='spike'
        print('   FLOWER card: arch',a,'petals',petals,'shape',r.get('petal_shape'),'sym',r.get('flower_symmetry'),'d %.1f cm'%(d*100),'florets',n,
              '| natural %.1f cm'%(nat*100),'gain %.2f (used %.2f)'%(g,g if tree else min(GAIN_MAX,g)),'-> card %.1f x %.1f cm'%(reach*100,reach*110),
              '| cards wanted',cards,'(byCrown',round(surf*PER_M2),')','| crossed' if a in LONG else '| single',
              '| share',sh,'| near florets B/L',nearN,'floret gain',['%.2f'%x for x in fg],'| catkin' if catkin else '', '| HANGS' if hang else '',
              '| centre',r.get('flower_center_color') or '-')
    else:
        print('   FLOWER: none drawn (flower_arch %r, flower_color %r, flower_form %r)'%(r.get('flower_arch'),r.get('flower_color'),r.get('flower_form')))
    if r.get('fruit_color'):
        form=r.get('fruit_form') if r.get('fruit_form') in FR_SIZE else 'berry'
        tree=(body(r)=='crown')
        sg=min(FR_GAIN_MAX,FR_GAIN+max(0,(H or 1)-1.5)/4)
        size=FR_SIZE[form]*(gain(pt,H) if tree else sg)
        on=min(FR_MAX,max(6,round(surf*FR_PER)))
        held=min(FR_MAX,max(6,round(surf*FR_PER*FR_HELD)))
        print('   FRUIT card: form',form,'colour',r['fruit_color'],'| life %.1f cm x gain %.2f -> %.1f cm'%(FR_SIZE[form]*100,(gain(pt,H) if tree else sg),size*100),
              '| bunches on',on,'held',held if r.get('fruit_held_until') else '-','| held until',r.get('fruit_held_until'),'| period',r.get('fruit_period'))
    else:
        print('   FRUIT: none drawn (no fruit_color; fruit_period %r)'%r.get('fruit_period'))
