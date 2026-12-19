from pathlib import Path
z=Path(__file__).parent
swift=(z/'ios.txt').read_text().splitlines()
kotlin=(z/'android.txt').read_text().splitlines()
assert len(swift)==len(kotlin)>0
maxdiff=0
for i,(s,k) in enumerate(zip(swift,kotlin)):
 a=list(map(float,s.split()));b=list(map(float,k.split()));assert len(a)==len(b)
 err=max(abs(x-y) for x,y in zip(a,b));maxdiff=max(err,maxdiff)
 assert err<1e-9, (i,s,k,err)
print(f'PASS {len(swift)} samples with 24/30/60/90/120 Hz, max difference {maxdiff:.5g}')
