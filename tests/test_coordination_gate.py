import copy
import hashlib
import unittest
from cora.portable_assurance import verify_coordination_gate, verify_project_prompt

class CoordinationGate(unittest.TestCase):
    def envelope(self, stage='PREPARED'):
        id='0'*32
        return dict(schema='cora-coordination/1',authority=0,coordinator='owner/programme',coordinator_head='1'*40,target='owner/target',operation=id,base='2'*64,ref='refs/heads/slice/'+id,tree='3'*64,effect=None if stage=='PREPARED' else '4'*64,stage=stage,external='BLOCKED_EXTERNAL',method_head='5'*40,prompt_sha256='6'*64,plan_sha256='7'*64)
    def test_bound(self):
        for stage in ('PREPARED','RECONCILED'):
            r=self.envelope(stage);self.assertEqual(verify_coordination_gate(r,copy.deepcopy(r),stage=stage)['authority'],0)
    def test_every_field_bound(self):
        r=self.envelope()
        for k in r:
            with self.subTest(k=k):
                bad=copy.deepcopy(r);bad[k]='not expected'
                with self.assertRaises(ValueError):verify_coordination_gate(bad,r,stage='PREPARED')
    def test_valid_but_foreign_readback(self):
        r=self.envelope();bad=copy.deepcopy(r);bad['plan_sha256']='8'*64
        with self.assertRaises(ValueError):verify_coordination_gate(bad,r,stage='PREPARED')
    def test_self_consistency_not_authority(self):
        for k,v in [('authority',1),('external','PASS'),('target','owner/programme'),('effect','4'*64),('base','f'*39),('plan_sha256','bad'),('ref','refs/heads/a//'+('0'*32))]:
            r=self.envelope();r[k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):verify_coordination_gate(r,copy.deepcopy(r),stage='PREPARED')
    def test_wrong_stage(self):
        r=self.envelope('RECONCILED')
        with self.assertRaises(ValueError):verify_coordination_gate(r,r,stage='PREPARED')

    def test_stage_confused_but_prepared_shape(self):
        r=self.envelope();r['stage']='RECONCILED'
        with self.assertRaises(ValueError):verify_coordination_gate(r,copy.deepcopy(r),stage='PREPARED')


class ProjectPromptBinding(unittest.TestCase):
    def test_generic_and_optional_adapter(self):
        canonical = b'public method'
        for full in (canonical, canonical + b'\n\nprivate adapter'):
            digest = lambda b: hashlib.sha256(b).hexdigest()
            r = verify_project_prompt(canonical, full, canonical_sha256=digest(canonical), composed_sha256=digest(full))
            self.assertEqual((r['authority'], r['external']), (0, 'BLOCKED_EXTERNAL'))
            self.assertNotIn('private adapter', str(r))
            for bad in (b'changed', canonical+b'\n\n', canonical+b'\nwrong'):
                with self.assertRaises(ValueError):
                    verify_project_prompt(canonical, bad, canonical_sha256=digest(canonical), composed_sha256=digest(bad))
            with self.assertRaises(ValueError):
                verify_project_prompt(canonical, full+b'!', canonical_sha256=digest(canonical), composed_sha256=digest(full))
            with self.assertRaises(ValueError):
                verify_project_prompt(canonical, full, canonical_sha256='0'*64, composed_sha256=digest(full))
