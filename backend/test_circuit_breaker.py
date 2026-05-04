import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.circuit_breaker import CircuitBreaker, CircuitState

class MockLLM:
    def __init__(self, fail_until_call: int):
        self.call_count = 0
        self.fail_until_call = fail_until_call
    
    def call(self):
        self.call_count += 1
        if self.call_count <= self.fail_until_call:
            raise Exception("LLM API timeout")
        return {"content": "Success response"}

async def test_circuit_breaker():
    breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=2)
    mock_llm = MockLLM(fail_until_call=5)
    
    for i in range(5):
        try:
            breaker.call(mock_llm.call)
            print(f"Call {i+1}: SUCCESS")
        except Exception:
            print(f"Call {i+1}: FAILED - State: {breaker.state.value}")
    
    assert breaker.state == CircuitState.OPEN
    
    result = breaker.call(lambda: None)
    assert result.get("fallback") == True
    
    await asyncio.sleep(3)
    mock_llm_ok = MockLLM(fail_until_call=0)
    breaker.call(mock_llm_ok.call)
    assert breaker.state == CircuitState.CLOSED
    
    print("All tests passed")

if __name__ == "__main__":
    asyncio.run(test_circuit_breaker())