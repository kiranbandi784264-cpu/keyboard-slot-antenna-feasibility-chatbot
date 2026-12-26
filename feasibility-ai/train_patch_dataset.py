import csv, random, pickle
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
rows=list(csv.DictReader(open('Cleaned_DataSet.csv')))
feats=[k for k in rows[0] if k!='S11_dB']
X=[[float(r[k]) for k in feats] for r in rows]; y=[float(r['S11_dB']) for r in rows]
idx=list(range(len(X))); random.Random(1).shuffle(idx)
tr,te=idx[:45000],idx[45000:]
m=HistGradientBoostingRegressor(max_iter=300,learning_rate=0.08)
m.fit([X[i] for i in tr],[y[i] for i in tr])
p=m.predict([X[i] for i in te])
print('features',feats)
print('test MAE dB',round(mean_absolute_error([y[i] for i in te],p),3),'R2',round(r2_score([y[i] for i in te],p),4),'n_test',len(te))
pickle.dump({'model':m,'feats':feats},open('patch_s11_model.pkl','wb'))
