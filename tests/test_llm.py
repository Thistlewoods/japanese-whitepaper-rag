import json

from jprag.config import Settings
from jprag.llm import EchoLLM, build_llm, provider_and_model


def test_judge_defaults_differ_from_answer_model():
    s = Settings(_env_file=None)
    assert provider_and_model(s, "judge") != provider_and_model(s, "answer")
    assert s.judge_model == "claude-sonnet-5-5"


def test_roles_read_their_own_settings(settings):
    s = settings.model_copy(update={"llm_model": "qwen2.5:14b", "judge_model": "claude-opus-5-5"})
    assert provider_and_model(s, "answer") == ("echo", "qwen2.5:14b")
    assert provider_and_model(s, "judge") == ("echo", "claude-opus-5-5")


def test_build_llm_by_role_offline(settings):
    assert isinstance(build_llm(settings), EchoLLM)
    assert isinstance(build_llm(settings, "judge"), EchoLLM)


def _ollama_with(handler):
    import httpx

    from jprag.llm import OllamaLLM

    llm = OllamaLLM("elyza-jp-8b", max_tokens=100, num_ctx=1000)
    llm.client = httpx.Client(base_url="http://ollama.test", transport=httpx.MockTransport(handler))
    return llm


def test_ollama_request_and_usage():
    import httpx

    sent = {}

    def handler(request):
        sent.update(json.loads(request.content))
        return httpx.Response(
            200,
            json={"message": {"content": "回答 [1]"}, "prompt_eval_count": 420, "eval_count": 37},
        )

    result = _ollama_with(handler).generate("sys", "user")
    assert (result.text, result.input_tokens, result.output_tokens) == ("回答 [1]", 420, 37)
    assert sent["options"] == {"num_ctx": 1000, "num_predict": 100, "temperature": 0.0}
    assert sent["stream"] is False and sent["messages"][0] == {"role": "system", "content": "sys"}


def test_ollama_warns_when_prompt_fills_context(caplog):
    import httpx

    llm = _ollama_with(lambda r: httpx.Response(200, json={}))
    llm.parse({"message": {"content": "x"}, "prompt_eval_count": 950}, 1.0)
    assert "truncated" in caplog.text


def test_ollama_models_are_priced_at_zero(settings):
    from jprag.pricing import cost_usd, price_table

    s = settings.model_copy(update={"llm_provider": "ollama", "llm_model": "swallow-8b"})
    assert cost_usd("swallow-8b", 3_500, 500, price_table(s)) == 0.0
