import unittest
from refresh_catalog import update, catalog

class TestCatalog(unittest.TestCase):
    def test_price(self):
        html='<article><h2>Test</h2><strong>월 7,000원</strong><a href="https://example.org"></a></article>'
        def change(s):
            return update(html,'https://example.org','Test',r'판매가 ([\d,]+)원',s,False)
        self.assertIn('월 7,500원',change('판매가 7,500원'))
        self.assertEqual(change('판매가 7,000원'),html)
        for raw in ('','판매가 8,000원 판매가 9,000원','판매가 90,000원','판매가 70,00원'):
            with self.assertRaises(ValueError):change(raw)
    def test_card(self):
        html='<article><h2>Pay</h2><strong>10%</strong>10% 할인 https://example.org</article>'
        self.assertIn('12%</strong>12% 할인',update(html,'https://example.org','Pay',r'AI (\d+)%','AI 12%',True))
    def test_models(self):
        import json
        row=dict(id='test/x:free',pricing=dict(prompt='0',completion='0'))
        paid=dict(id='test/y:free',pricing=dict(prompt='1',completion='0'))
        self.assertEqual(len(catalog('openrouter',json.dumps(dict(data=[row,row,paid])))),1)

if __name__=='__main__':unittest.main()
