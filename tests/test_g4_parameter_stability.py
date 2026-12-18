import json
from types import SimpleNamespace as NS
import numpy as np
import pytest
from scipy.linalg import cho_factor, cho_solve
from tools import run_g4_parameter_stability as m


def fixture(lower=True):
    cov = np.array([[2.,.4],[.4,1.]])
    factor = cho_factor(cov,lower=lower)
    data = NS(pantheon=NS(n=2,cholesky=factor),cc=NS(n=1,sigma=np.array([2.])),
              desi=NS(n=2,cholesky=factor),n=5)
    def components(data,model,p):
        a=np.array([p[0],p[1]]); b=np.array([p[0]-p[1]]); c=np.array([p[1],-p[0]])
        aw=cho_solve(factor,a); cw=cho_solve(factor,c)
        parts=[float(a@aw),float(b@b/4),float(c@cw)]
        return dict(zip(m.BLOCKS,parts),total=sum(parts),pantheon_weighted=aw,cc_weighted=b/4,desi_weighted=cw)
    g4=NS(MODEL_ORDER=('LCDM','RLL'),parameter_names=lambda name:('x','y'),
          bounds=lambda name:((0,1),(0,1)),profiled_components=components)
    rows=[dict(model=name,x=.4,y=.6,chi2=components(data,name,[.4,.6])['total']) for name in g4.MODEL_ORDER]
    return g4,data,{'rows':rows,'datasets':{'N_total':5}}


@pytest.mark.parametrize('lower',[True,False])
def test_canonical_whitening(lower):
    g4,data,receipt=fixture(lower)
    result=m.diagnose(g4,data,receipt)
    for name,value in result.items():
        assert value['diagnostic']['rank']==2
        assert value['diagnostic']['settled']
        chi=value['diagnostic']['chi2']
        assert sum(value['survey_chi2'].values())==pytest.approx(chi)
        assert sum(value['overlap_layers']['layer_energy'])==pytest.approx(chi)


def test_frozen_fit_and_component_rejected():
    g4,data,receipt=fixture()
    receipt['rows'][0]['chi2']+=1
    with pytest.raises(ValueError,match='frozen fit'): m.diagnose(g4,data,receipt)
    original=g4.profiled_components
    g4.profiled_components=lambda *args: {**original(*args),'DESI':100.}
    with pytest.raises(ValueError,match='component mismatch'): m.residual_blocks(g4,data,'RLL',[.4,.6])


def test_model_order_and_domain_rejected():
    g4,data,receipt=fixture()
    receipt['rows'].reverse()
    with pytest.raises(ValueError,match='model order'): m.diagnose(g4,data,receipt)
    receipt['rows'].reverse()
    original=g4.profiled_components
    def constrained(data,name,p):
        if p[0]>.4: raise ValueError('domain boundary')
        return original(data,name,p)
    g4.profiled_components=constrained
    with pytest.raises(ValueError,match='domain boundary'): m.diagnose(g4,data,receipt)


def bindings(tmp_path):
    g4=NS(ROOT=tmp_path)
    for key in m.INPUTS:
        path=tmp_path/key; path.write_text(key); setattr(g4,key,path)
    receipt=tmp_path/'receipt.json'; receipt.write_text('{}')
    manifest=tmp_path/'manifest.json'
    expected={'state':'READY_G5_CANONICAL_BACKGROUND_LIKELIHOOD','g4_receipt_path':str(receipt),
              'input_sha256':{key:m.digest(tmp_path/key) for key in m.INPUTS},'executor_sha256':'fixture','claim_allowed':False}
    manifest.write_text(json.dumps(expected))
    g5=NS(build_manifest=lambda *args:expected)
    return g4,g5,receipt,manifest,expected


def test_binding_and_mutants(tmp_path):
    g4,g5,receipt,manifest,expected=bindings(tmp_path)
    assert m.verify_binding(g4,g5,receipt,manifest)[0]==m.digest(receipt)
    for change in ({'claim_allowed':True},{'extra':1},{'g4_receipt_path':''}):
        manifest.write_text(json.dumps({**expected,**change}))
        with pytest.raises(ValueError): m.verify_binding(g4,g5,receipt,manifest)
    manifest.write_text(json.dumps(expected)); (tmp_path/m.INPUTS[0]).write_text('changed')
    with pytest.raises(ValueError,match='input hash'): m.verify_binding(g4,g5,receipt,manifest)


def test_wrong_input_set(tmp_path):
    g4,g5,receipt,manifest,expected=bindings(tmp_path)
    expected['input_sha256'].pop(m.INPUTS[0]); manifest.write_text(json.dumps(expected))
    with pytest.raises(ValueError,match='input set'): m.verify_binding(g4,g5,receipt,manifest)
