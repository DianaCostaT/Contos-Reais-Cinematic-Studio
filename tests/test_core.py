import unittest
from engine.trajectory import sample
from engine.manifest import validate
class Core(unittest.TestCase):
    def test_interpolation(self):
        self.assertEqual(sample([[0,0,0,0],[2,4,6,8]],1),(2,3,4))
    def test_manifest(self):
        d={"width":720,"height":1280,"fps":24,"duration":2,"aircraft":{"path":[[0,0,0,0],[2,0,2,0]]},"shots":[{"start":0,"end":2,"camera":"chase"}]}
        validate(d)
        d["shots"][0]["end"]=1
        with self.assertRaises(ValueError): validate(d)
if __name__=="__main__": unittest.main()
