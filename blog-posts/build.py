import json,sys
sys.path.insert(0,'.')
import part1,part2,part3
P=part1.P+part2.P+part3.P
json.dump(P,open('posts.json','w',encoding='utf8'),ensure_ascii=False)
print(len(P),'posts')
