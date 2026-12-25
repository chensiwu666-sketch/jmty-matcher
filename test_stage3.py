# -*- coding: utf-8 -*-
"""过滤规则单元测试。跑法：py -3 -m unittest test_stage3 -v

只测不联网的纯函数（相似度/配件/故障/型号/骗局/成交/金额/日期/邮寄），
每个测试对应一个曾经踩过的坑或一条判定规则。"""
import unittest, datetime
from jmty import valid_model, yen, date_key, age_days
import stage3_match as s3


class TestSim(unittest.TestCase):
    def test_short_query_not_full_score_on_long_title(self):
        # 坑：包含度让短词被长标题包含就 1.0（3DSLL 匹配到 3DS 充电线）；对称 Dice 后应低
        self.assertLess(s3.sim("3DSLL", "3DS 充電ケーブル"), 0.5)

    def test_identical_is_one(self):
        self.assertEqual(s3.sim("iPhone", "iPhone"), 1.0)

    def test_empty_is_zero(self):
        self.assertEqual(s3.sim("", "iPhone"), 0.0)


class TestAccessory(unittest.TestCase):
    def test_cable_is_accessory(self):
        self.assertTrue(s3.is_accessory("iPhone 充電ケーブル"))

    def test_case_is_accessory(self):
        self.assertTrue(s3.is_accessory("iPhone ケース"))

    def test_body_is_not_accessory(self):
        self.assertFalse(s3.is_accessory("iPhone13"))

    def test_bundle_with_case_is_not_accessory(self):
        # 坑：「本体 ケース付き」套装不算配件，结尾不是ケース
        self.assertFalse(s3.is_accessory("本体 ケース付き"))


class TestJunk(unittest.TestCase):
    def test_junk_word(self):
        self.assertTrue(s3.is_junk("ジャンク iPhone"))

    def test_broken_word(self):
        self.assertTrue(s3.is_junk("壊れてます"))

    def test_working_is_not_junk(self):
        self.assertFalse(s3.is_junk("iPhone 動作良好"))


class TestValidModel(unittest.TestCase):
    def test_headphones(self):
        self.assertTrue(valid_model("WH-1000XM4"))

    def test_tire_size(self):
        self.assertTrue(valid_model("155/65R13"))

    def test_capacity(self):
        self.assertTrue(valid_model("45L"))

    def test_llm_garbage_is_invalid(self):
        # 坑：LLM 抽错的型号（9896A）不该拿去搜，否则搜出完全不相关的东西
        self.assertFalse(valid_model("9896A"))

    def test_pure_year_is_invalid(self):
        self.assertFalse(valid_model("2023"))

    def test_range_is_invalid(self):
        self.assertFalse(valid_model("80〜90"))

    def test_short_is_invalid(self):
        self.assertFalse(valid_model("台"))


class TestScam(unittest.TestCase):
    def test_prepay(self):
        self.assertTrue(s3.has("先払いでお願いします", s3.SCAM_SALE))

    def test_bank_transfer_only(self):
        self.assertTrue(s3.has("振込のみ", s3.SCAM_SALE))

    def test_normal_post_no_scam(self):
        self.assertEqual(s3.has("正常な出品です", s3.SCAM_SALE), [])


class TestSold(unittest.TestCase):
    def test_trading(self):
        self.assertIsNotNone(s3.SOLD_RE.search("取引中です"))

    def test_sold_out(self):
        self.assertIsNotNone(s3.SOLD_RE.search("売約済"))

    def test_on_sale_not_sold(self):
        self.assertIsNone(s3.SOLD_RE.search("出品中です"))


class TestYen(unittest.TestCase):
    def test_with_comma(self):
        self.assertEqual(yen("3,000円"), 3000)

    def test_free(self):
        self.assertEqual(yen("無料"), 0)

    def test_plain_number(self):
        self.assertEqual(yen("500"), 500)


class TestDate(unittest.TestCase):
    def test_future_date_goes_last_year(self):
        # 坑：今天 11/9、帖子写 11/29 → 去年，否则 age 变负让旧帖排最前
        now = datetime.datetime(2026, 11, 9)
        self.assertEqual(date_key("11/29", now), datetime.date(2025, 11, 29))

    def test_age_days_today(self):
        now = datetime.datetime(2026, 11, 9)
        self.assertEqual(age_days("11/9", now), 0)


class TestShipEstimate(unittest.TestCase):
    def test_selfpick(self):
        mode, ship, why = s3.ship_estimate("", "手渡しでお願いします", 1000)
        self.assertEqual(mode, "selfpick")

    def test_free_ship(self):
        mode, ship, why = s3.ship_estimate("", "送料込みです", 1000)
        self.assertEqual(mode, "free")
        self.assertEqual(ship, 0)


if __name__ == "__main__":
    unittest.main()
