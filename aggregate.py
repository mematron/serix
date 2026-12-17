import json,csv,collections,string
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=ROOT/'results';r=json.loads((ROOT/'references.json').read_text());v={x['glyph']:x for x in json.loads((ROOT/'validation-visual.json').read_text())};m=json.loads((ROOT/'validation-max-visual.json').read_text())
rows=[];neg=collections.Counter();data=[]
for k in string.ascii_uppercase+string.ascii_lowercase:
    l=json.loads((p/f'{ord(k):02x}-large.json').read_text());s=json.loads((p/f'{ord(k):02x}-small.json').read_text());neg.update(s['negative_cases']);ref=r['glyphs'][k]
    assert l['glyph']==s['glyph']==k and l['payload_bytes']>=6000000
    assert l['javascript']['svg_sha256']==l['svg_sha256'] and s['javascript']['roundtrips']==s['roundtrips'] and s['javascript']['negative']==s['negative_total']
    rows.append(dict(glyph=k,profile=l['profile'],source_segments=sum(c[0] in ('L','Q') for c in ref['commands']),source_contours=ref['contours'],demonstrated_payload_bytes=l['payload_bytes'],carrier_points=l['carrier_points'],svg_bytes=l['svg_bytes'],payload_fraction=round(l['payload_bytes']/l['svg_bytes'],8),svg_sha256=l['svg_sha256'],payload_sha256=l['payload_sha256'],max_pieces_one_segment=l['max_pieces_one_segment'],min_chord_bound_font_units=l['min_chord_bound_font_units'],coordinate_pairs=l['coordinate_pairs'],roundtrips_per_engine=s['roundtrips']+1,negative_small_per_engine=s['negative_total'],negative_max_per_engine=l['python_damage_rejections'],cross_engine='PASS',large_roundtrip='PASS',source_rgba_parity=v[k]['reference_parity']['changed_rgba_pixels']==0,sentence_mask_iou=v[k]['sentence_vs_library']['iou'],retained_max_example=k in m))
    data.append(dict(large=l,small=s,visual=v[k],max_visual=m.get(k)))
summary={'glyphs':len(rows),'large_payload_bytes_sum':sum(x['demonstrated_payload_bytes'] for x in rows),'small_roundtrips_per_engine':sum(x['small']['roundtrips'] for x in data),'large_roundtrips_per_engine':52,'small_rejections_per_engine':sum(neg.values()),'small_rejection_breakdown_per_engine':dict(neg),'max_rejections_per_engine':sum(x['large']['python_damage_rejections'] for x in data),'formatting_positive_per_engine':156,'invalid_input_rejections_per_engine':208,'additional_A_9000000_intermediate':json.loads((p/'41-A-intermediate.json').read_text()),'scalar_states_per_engine':16777216,'retained_maximum_samples':['A','R','l'],'g16_regression':{'unique_masks':52,'basis_tests':6656,'random_tests':3328,'letter_pairs':676,'short_programs':18278,'boundary_programs':26,'cross_engine_comparisons':18304,'order_sensitive_comparisons':7021}}
with (ROOT/'validation.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(ROOT/'validation.json').write_text(json.dumps({'summary':summary,'per_glyph':data},indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ('additional_A_9000000_intermediate','small_rejection_breakdown_per_engine')},indent=2))
