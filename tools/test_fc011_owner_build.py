import unittest
from fc011_owner_build import validate, SOURCE, OWNER, HUB
from unittest.mock import patch


class Owner(unittest.TestCase):
    def test_exact_push(self):
        env = dict(GITHUB_ACTOR=OWNER, GITHUB_REPOSITORY=HUB, GITHUB_RUN_ATTEMPT='1',
                   GITHUB_EVENT_NAME='push', GITHUB_SHA='a'*40, GITHUB_WORKFLOW_SHA='a'*40)
        event = dict(sender=dict(id=42,login=OWNER),repository=dict(owner=dict(id=42),
                     full_name=HUB,private=False,fork=False),before='b'*40,after='a'*40,
                     ref='refs/heads/main',forced=False)
        row = dict(worker_parent='b'*40,service='DEV_TEST',test='patch_exec_private_build',
                   requester=OWNER,publication_authorized=False,expected_head='c'*40,
                   patch_repository=OWNER+'/FloppyChat',branch_owner='LINE-1',branch='line/1-core',
                   repository=SOURCE,patch_sha256='0'*64)
        registry = dict(schema_version=1,reserved=[],associations=[dict(actor='LINE-1',
                        repository=SOURCE,authorized_branches=['line/1-core'])])
        self.assertTrue(validate(event,env,row,registry))
        with patch.dict(row, patch_repository=SOURCE):
            self.assertTrue(validate(event,env,row,registry))
        with patch.dict(row, patch_repository='other'), self.assertRaises(ValueError):
            validate(event,env,row,registry)
        for obj,key,bad in [(event,'forced',True),(env,'GITHUB_ACTOR','bot'),(event,'before','wrong'),
                            (row,'branch','main'),(row,'publication_authorized',True),
                            (env,'GITHUB_RUN_ATTEMPT','2'),(env,'GITHUB_WORKFLOW_SHA','bad')]:
            with patch.dict(obj,{key:bad}),self.assertRaises(ValueError):
                validate(event,env,row,registry)
