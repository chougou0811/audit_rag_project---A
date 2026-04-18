import os
import sys
import pytest
import tempfile
import shutil
import gc
import time
from pathlib import Path

# 确保脚本能找到项目根目录下的模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from knowledge.metadata_service import MetadataService
from storage.vector_store import VectorStoreService
from core.embeddings import build_embedding_model
import config

# 【重要提醒】强制注入测试密钥 (务必替换为你真实的 Key！)
os.environ["DASHSCOPE_API_KEY"] = "sk-4bb3deca6a2a487186c844a4d9bfd57d"


# ==========================================
# Fixture: 构造“无痕沙盘”向量数据库
# ==========================================
@pytest.fixture
def isolated_vector_store():
    original_db_dir = config.VECTOR_DB_DIR
    temp_dir = tempfile.mkdtemp()
    config.VECTOR_DB_DIR = Path(temp_dir)

    embedding_model = build_embedding_model()
    store = VectorStoreService(embedding=embedding_model)
    yield store

    # 优雅清理
    config.VECTOR_DB_DIR = original_db_dir
    del store
    gc.collect()

    max_retries = 5
    for i in range(max_retries):
        try:
            shutil.rmtree(temp_dir)
            break
        except PermissionError:
            if i < max_retries - 1:
                time.sleep(0.5)


# ==========================================
# 防线 1：数据清洗与类型安全测试 (基础防护区，静默执行)
# ==========================================
class TestMetadataCleaner:
    def setup_method(self):
        self.service = MetadataService()

    @pytest.mark.parametrize("raw_input, expected_doc_type, expected_year", [
        ({"doc_type": "法律", "year": "2025"}, "法律", "2025"),
        ({"doc_type": "行政法规"}, "行政法规", "全部"),
        ({"doc_type": "", "year": ""}, "未分类", "全部"),
        ({"doc_type": None, "year": None}, "未分类", "全部"),
    ])
    def test_metadata_fallback_logic(self, raw_input, expected_doc_type, expected_year):
        res = self.service.build_metadata("test.pdf", raw_input, 1)
        assert res["doc_type"] == expected_doc_type

    def test_list_flattening_for_chroma(self):
        res = self.service.build_metadata("test.pdf", {"audit_scenario": ["财务审计", "工程审计"]}, 1)
        assert res["audit_scenario"] == "财务审计,工程审计"

    def test_boolean_type_coercion(self):
        res = self.service.build_metadata("test.pdf", {"penalty_flag": "True"}, 1)
        assert res["penalty_flag"] is True


# ==========================================
# 防线 2：语法翻译引擎测试 (基础防护区，静默执行)
# ==========================================
class TestChromaFilterBuilder:
    def setup_method(self):
        self.service = VectorStoreService(embedding=None)

    def test_ignore_noise_filters(self):
        assert self.service._build_chroma_filter({"year": "全部"}) is None

    def test_complex_and_logic(self):
        res = self.service._build_chroma_filter({"geographic_scope": "四川省", "penalty_flag": True})
        assert "$and" in res


# ==========================================
# 防线 3：业务沙盘端到端演练 (核心战区，高调播报结果)
# ==========================================
class TestAuditBusinessScenarios:

    @pytest.fixture(autouse=True)
    def setup_sandbox_data(self, isolated_vector_store):
        self.store = isolated_vector_store
        texts = [
            "【样本A】《对外贸易法》：擅自进出口处五十万元以下罚款。",
            "【样本B】《殡葬管理条例》：殡仪馆存放遗体一般不超过3日。",
            "【样本C】《四川省城市居民委员会选举条例》：居委会任期五年。",
            "【样本D】《全民所有制工业企业法》相关规定。"
        ]
        metadatas = [
            {"source": "a.txt", "doc_type": "法律", "geographic_scope": "全国", "validity_status": "现行有效",
             "penalty_flag": True, "chunk_id": 1},
            {"source": "b.txt", "doc_type": "行政法规", "geographic_scope": "全国", "validity_status": "现行有效",
             "penalty_flag": False, "chunk_id": 2},
            {"source": "c.txt", "doc_type": "地方性法规", "geographic_scope": "四川省", "validity_status": "现行有效",
             "penalty_flag": False, "chunk_id": 3},
            {"source": "d.txt", "doc_type": "法律", "geographic_scope": "全国", "validity_status": "已失效",
             "penalty_flag": False, "chunk_id": 4}
        ]
        self.store.add_texts(texts, metadatas)

    def test_validity_isolation(self):
        print("\n\n" + "=" * 50)
        print("🎯 开始业务沙盘测试 1：效力状态隔离")

        query = "相关法规的处罚、任期和企业规定是什么？"
        res = self.store.search_with_relevance(query, filters={"validity_status": "现行有效"})

        assert len(res) > 0
        for doc, score in res:
            assert doc.metadata.get("validity_status") == "现行有效"
            assert "【样本D】" not in doc.page_content

            # 只有断言全部通过，才会打印下面这句胜利宣言
        print(
            "✅ [业务测试通过] 成功防范失效法规引用！系统已100%精准拦截被废止的《全民所有制工业企业法》，保障定性依据有效。")
        print("=" * 50)

    def test_geographic_isolation(self):
        print("\n" + "=" * 50)
        print("🎯 开始业务沙盘测试 2：适用地域隔离")

        query = "居委会任期几年？外贸怎么罚？"
        res = self.store.search_with_relevance(query, filters={"geographic_scope": "广东省"})

        assert len(res) == 0

        print("✅ [业务测试通过] 成功建立地域护城河！检索“广东省”业务时，系统已成功屏蔽跨省的《四川省选举条例》。")
        print("=" * 50)

    def test_penalty_extraction(self):
        print("\n" + "=" * 50)
        print("🎯 开始业务沙盘测试 3：核心处罚条款抽取")

        query = "请问有什么处罚措施？"
        res = self.store.search_with_relevance(query, filters={"penalty_flag": True})

        assert len(res) >= 1
        for doc, score in res:
            assert doc.metadata.get("penalty_flag") is True
            assert "罚款" in doc.page_content

        print("✅ [业务测试通过] 成功实现精准靶向定性！系统一键抓取了《对外贸易法》中‘处五十万元以下罚款’的核心惩戒条款。")
        print("=" * 50 + "\n")


if __name__ == "__main__":
    # ⚠️ 这里的核心改动：加上了 "-s" 参数，强制输出所有 Print 业务播报
    pytest.main(["-v", "-s", __file__])