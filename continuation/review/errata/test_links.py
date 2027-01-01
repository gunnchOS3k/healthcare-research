import unittest,json
import verify_links as v
class Crossref(unittest.TestCase):
    def test_works(self):
        for k,d in v.items.items():
            z=json.loads((v.D/(k+'.json')).read_text())
            self.assertEqual(z['fields']['DOI'].lower(),d)
            self.assertEqual(z['url'],'https://api.crossref.org/works/'+d)
            self.assertEqual(len(z['digest']),64)
    def test_direction(self):
        def meta(k):return json.loads((v.D/(k+'.json')).read_text())['fields']
        x=meta('A02');self.assertFalse(x['update-to'])
        self.assertEqual((x['volume'],x['issue'],x['page']),('50','5','534'))
        self.assertEqual(meta('G14')['update-to'][0]['DOI'],'10.1016/j.ajic.2012.02.029')
        self.assertIn('Correction',meta('G11')['title'][0])
        self.assertIn('E876',meta('G18')['page'])
