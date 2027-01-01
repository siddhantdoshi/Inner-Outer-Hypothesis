"""Grammar slots in Grierson's 1928 list: every slot the list allows, fixed 2027-01-01 before any branch or map was compared. slot -> (type, item numbers, what to compare)"""
SLOTS={
'possessive: my':('ending',[14,15],"what turns 'I' into 'my' (ignore the stem for 'I')"),
'possessive: our':('ending',[16,17],"what turns 'we' into 'our'"),
'possessive: his':('ending',[22,23],"what turns 'he' into 'his'"),
'plural: they':('ending',[22,24],"how 'they' is made from 'he'"),
'noun: of a father':('ending',[61,62],"the ending or marker meaning 'of'"),
'noun: to a father':('ending',[61,63],"the ending or marker meaning 'to'"),
'noun: from a father':('ending',[61,64],"the ending or marker meaning 'from'"),
'plural: fathers':('ending',[61,66],'the plural ending or marker'),
'plural: horses':('ending',[80,82],'the plural ending or marker'),
'plural: mares':('ending',[81,83],'the plural ending or marker'),
'plural: of fathers':('ending',[66,67],"the plural ending used before 'of' (not the 'of' marker itself)"),
'feminine: bitch':('ending',[88,89],"how the female is made from the male (a separate word counts as its own way)"),
'verb: I beat':('ending',[138,139],'the personal ending'),
'verb: thou beatest':('ending',[138,140],'the personal ending'),
'verb: he beats':('ending',[138,141],'the personal ending'),
'verb: we beat':('ending',[138,142],'the personal ending'),
'verb: you beat':('ending',[138,143],'the personal ending'),
'verb: they beat':('ending',[138,144],'the personal ending'),
'past: he beat':('ending',[138,147],'the past marker (not the personal ending)'),
'past: I beat':('ending',[138,145],'the personal ending in the past, and whether there is one'),
'past: they beat':('ending',[138,150],'the personal ending in the past, and whether there is one'),
'past: subject form':('ending',[22,147],"whether 'he' takes a special form or marker as subject of 'beat' in the past, and which"),
'future: he will beat':('ending',[138,153],'the future marker (not the personal ending)'),
'future: I shall beat':('ending',[138,151],'the future marker with the first person'),
'is':('word',[128],"the verb 'is' (ignore 'he')"),
'was':('word',[134],"the verb 'was' (ignore 'he')"),
'up':('word',[105],'the word'),'down':('word',[106],'the word'),'before':('word',[109],'the word'),'behind':('word',[110],'the word'),
'what':('word',[112],'the word'),'why':('word',[113],'the word'),'but':('word',[115],'the word'),'yes':('word',[116],'the word'),'no':('word',[117],'the word')}
# inflected or repeated items that are neither a slot above nor a separate word
REPEATS=[19,21,25,65,68,69,79,85,86,87,90,91,93,94,96,97,99,100,101,102,103,126,127,129,130,131,132,133,135,136,137,140,142,143,146,148,149,152,154,155,156,157,158,159,160,161,162,163,164,165,166,167,168]
USED={k for _,(t,i,_) in SLOTS.items() for k in i}
WORDS=[k for k in range(1,169) if k not in REPEATS and k not in(15,17,23,24,62,63,64,66,67,82,83,128,134,105,106,109,110,112,113,115,116,117,139,141,144,145,147,150,151,153)]
if __name__=='__main__': print(len(SLOTS),'slots;',len(WORDS),'words:',WORDS)
