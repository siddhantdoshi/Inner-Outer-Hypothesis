"""How much does searching an old text of an in-between language change the odds that it once HAD the form and lost it?
Loss date taken as equally likely at any time from arrival (1500 BCE) to today. d = chance the text would show the form if the language had it."""
import math
A,NOW=-1500,2026
print('NOT FOUND in a middle text of date t -> "had it and lost it" keeps this fraction of its weight; strength gain = 1/fraction')
for t,n in ((1575,'c. 1575 (Old Awadhi, Braj)'),(1200,'c. 1200'),(800,'c. 800 (late Prakrit, Apabhramsha)'),(-250,'c. 250 BCE (Ashokan)'),(-1000,'c. 1000 BCE (Vedic)')):
    print(f'{n:38s}',*[f'd={d}: x{1/(((t-A)+(NOW-t)*(1-d))/(NOW-A)):.1f}' for d in (.3,.9,1)])
print('\nwords of text needed for 95% chance of seeing a form at least once'); 
for n,r in (('"is" (1 in 20)',20),('"much" (1 in 500)',500),('juth- (148 in Chhattisgarhi web text of ~33.7M characters, ~5.2 per word)',33680439/5.2/148)): print(f'{n}: 1 in {r:,.0f} -> {3*r:,.0f} words')
print('\nposterior for TWO, starting from 10% and 25% belief')
for b in (1/10,1/3,1,10,100,1000): print(b,*[f'{o*b/(1+o*b):.0%}' for o in (1/9,1/3)])
print('\nper-form limits at share carried theta: weakest = 1-theta'); print({t:round(1-t,2) for t in(.05,.15,.3)},'| 20 forms with no pattern at 15%:',round(.85**20,3))
print('\nspread along n borders, chance of crossing each p'); 
for p in (.5,.7,.9): print(p,{n:round(p**n,3) for n in(2,4,6,8,10)})
