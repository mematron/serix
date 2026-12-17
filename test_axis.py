from micro52 import AXIS,point_offset,read_axis
for v in range(AXIS+1):
    assert read_axis(point_offset(v))==v
print(f'Python: all {AXIS+1:,} scalar states passed.')
