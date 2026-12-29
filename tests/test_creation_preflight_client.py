import copy
import contextlib
import io
import json
import unittest
from unittest.mock import patch
import ads
import remote_client
import settings
from product_validation import validate_selling_points


class PreflightClientTests(unittest.TestCase):
    def test_event_cli_preserves_requested_roi_window_without_writing_in_preview(self):
        for mode in (None, '7d', '30d'):
            argv=['ads.py','--account','example','--dry-run','--run-id','event-preview-001','ensure-game-events']
            if mode:argv.extend(['--roi-mode',mode])
            with self.subTest(mode=mode), patch('sys.argv',argv), \
                    patch.object(ads,'select_account',return_value=123), \
                    patch.object(ads,'save'),patch.object(ads,'execute_plan') as execute, \
                    contextlib.redirect_stdout(io.StringIO()) as output:
                ads.main()
                preview=json.loads(output.getvalue().split('\n',1)[1])
                self.assertEqual(preview['steps'],[{'op':'ensure_game_events','args':{'roi_mode':mode} if mode else {}}])
                execute.assert_not_called()

    def test_product_patch_preserves_existing_landing_parameters(self):
        page='https://www.chengzijianzhan.com/tetris/page/1234567890?source=original&callback=a%2Fb&promotionid=__PROMOTION_ID__'
        current={'promotion_materials':{'external_url_material_list':[page],
            'product_info':{'titles':['Game'],'image_ids':['i'],'selling_points':['体验游戏乐趣'],'echo_titles':[]}}}
        result=ads.merge_ad_patch(current,{'promotion_materials':{'product_info':{'selling_points':['开启趣味挑战']}}})
        self.assertEqual(result['promotion_materials']['external_url_material_list'],[page])
        self.assertNotIn('echo_titles',result['promotion_materials']['product_info'])

    def test_batch_preserves_complete_product_and_landing_query(self):
        product={'titles':['Game'],'image_ids':['account-image'],'selling_points':['体验游戏乐趣']}
        page='https://www.chengzijianzhan.com/tetris/page/1234567890?channel=team&value=a%2Fb'
        rows=[{'name':'test','video_id':'v','cover_id':'c','product_info':copy.deepcopy(product),'landing_page':page}]
        item=ads.batch_items(rows,300,roi=0.8)[0]
        self.assertEqual(item['ad']['product_info'],product)
        self.assertEqual(item['ad']['landing_page'],page)
        ads.creation_plan([item],'client-roundtrip-test')

    def test_smart_status_cannot_bypass_local_read_only_mode(self):
        config={'access_mode':'read_only','base_url':'https://gateway.example','key':'ab'*32,
                'accounts':{'one':{'id':'123'}},'default_account':'one'}
        with patch.object(settings,'load',return_value=config),patch.object(remote_client,'build_opener') as network:
            with self.assertRaises(PermissionError):
                remote_client.submit('ubmax_pro_set_material_status',{'project_id':1,'material_ids':[2],'opt_status':'DISABLE'},'one-write')
            network.assert_not_called()

    def test_portable_validation_accepts_valid_ascii_half_width(self):
        product={'titles':['Game'],'image_ids':['account-image'],'selling_points':['A'*12]}
        ads.creation.validate('new_ad',{'creation_id':'portable-product-1','project_id':1,
            'ad':{'name':'test','video_id':'v','cover_id':'c','product_info':product}})
        product['selling_points']=['A'*19]
        with self.assertRaises(ValueError):
            ads.creation.validate('new_ad',{'creation_id':'portable-product-2','project_id':1,
                'ad':{'name':'test','video_id':'v','cover_id':'c','product_info':product}})
