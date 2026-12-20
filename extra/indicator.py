"""Alleen openbare pilotobjecten. Geen tracking of doorsturen van tokens."""
import argparse, datetime, json, os, re, sys, math
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError
from urllib.parse import urlencode

class GeenRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def haal(url,key=None):
    req=Request(url,headers={'Accept':'application/json'})
    if key:
        req.add_unredirected_header('Authorization',key)
    with build_opener(GeenRedirect).open(req, timeout=20) as r:
        raw=r.read(1000001)
    if len(raw)>1000000:
        raise ValueError()
    return json.loads(raw)

def lees(code,fetch=haal):
    if re.fullmatch('BU[0-9]{8}',code):
        url='https://geo.leefbaarometer.nl/lbm3/ows?'+urlencode(dict(service='WFS',version='2.0.0',request='GetFeature',typeNames='lbm3:buurtscore24',count=2,outputFormat='application/json',propertyName='id,name,gemeente,year,lbm,kscore',CQL_FILTER=f"id='{code}'"))
        data=fetch(url)
        p,=data['features']
        p=p['properties']
        if p['id']!=code or p['year']!=2024 or p['kscore'] not in range(1,10) or not math.isfinite(p['lbm']):
            raise ValueError()
        resultaat={k:p[k] for k in ('id','name','gemeente','year','lbm','kscore')}
    elif re.fullmatch('[0-9]{16}',code):
        key=os.environ.get('EP_ONLINE_KEY')
        if not key:
            raise PermissionError()
        url='https://public.ep-online.nl/api/v5/PandEnergielabel/AdresseerbaarObject/'+code
        data=fetch(url,key)
        if not isinstance(data,list) or not data or any(str(x['BAGVerblijfsobjectID'])!=code or not x['Energieklasse'] for x in data):
            raise ValueError()
        resultaat=[{k:p[k] for k in ('BAGVerblijfsobjectID','Energieklasse','Registratiedatum','Geldig_tot','Status')} for p in data]
    else:
        raise ValueError()
    return dict(url=url,opgehaald_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),resultaat=resultaat)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Leefbaarometer 2024 via buurtcode of EP-online v5 via BAG VBO-ID')
    parser.add_argument('code')
    try:
        print(json.dumps(lees(parser.parse_args().code),indent=2,ensure_ascii=False))
    except PermissionError:
        sys.exit('Gestopt. EP_ONLINE_KEY ontbreekt of toegang geweigerd.')
    except HTTPError as e:
        sys.exit(f'Geen resultaat. HTTP {e.code}.')
    except Exception:
        sys.exit('Gestopt. Controleer invoer, verbinding en bronschema. Geen betrouwbare match.')
