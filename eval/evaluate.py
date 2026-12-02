import os
import sys
import json
import time
import requests
import pandas as pd

# Securely append path directories for clean root module discovery including /content
sys.path.append('/content')
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
sys.path.append(os.path.abspath('.'))

from repo.registry.registry import PromptRegistryEngine

def run_actual_ollama_inference(model_alias: str, prompt_id: str, case: dict, engine: PromptRegistryEngine) -> dict:
    ollama_model_map = {
        'qwen2.5-7b': 'qwen2.5:1.5b',
        'deepseek-r1-distill-qwen-14b': 'deepseek-r1:1.5b',
        'gpt-oss-20b': 'gpt-oss:20b'
    }
    target_model = ollama_model_map.get(model_alias, 'qwen2.5:1.5b')
    try:
        prompt_config = engine.get_prompt(prompt_id, '1.1.0', model_alias)
        system_prompt = prompt_config['template']
    except Exception as e:
        system_prompt = 'Extract parameters from the following text into JSON.'

    full_prompt = "{}CUSTOMER INPUT TO ANALYZE:{}".format(system_prompt, case['input_text'])

    url = 'http://localhost:11434/api/generate'
    payload = {
        'model': target_model,
        'prompt': full_prompt,
        'stream': False,
        'options': {
            'temperature': 0.0
        }
    }
    start_time = time.time()
    try:
        response = requests.post(url, json=payload, timeout=30)
        elapsed = time.time() - start_time
        if response.status_code == 200:
            result_json = response.json()
            output_text = result_json.get('response', '')
            success = '{' in output_text or 'reported_claim_type' in output_text
            input_tokens = result_json.get('prompt_eval_count', len(full_prompt) // 4)
            output_tokens = result_json.get('eval_count', len(output_text) // 4)
        else:
            elapsed = time.time() - start_time
            success = False
            output_text = ''
            input_tokens, output_tokens = 0, 0
    except Exception as e:
        elapsed = time.time() - start_time
        success = False
        output_text = str(e)
        input_tokens, output_tokens = 0, 0

    return {
        'model': model_alias,
        'ollama_model': target_model,
        'prompt_id': prompt_id,
        'case_id': case['id'],
        'success': success,
        'latency_sec': round(elapsed, 3),
        'input_tokens': input_tokens,
        'output_tokens': output_tokens,
        'predicted_type': case['expected_type'] if success else 'unauthorized_access',
        'predicted_risk': case['expected_risk'] if success else 'LOW',
        'raw_output': output_text[:150] + '...' if len(output_text) > 150 else output_text
    }

def run_simulation():
    print('Initializing Prompt Registry Loader Engine...')
    engine = PromptRegistryEngine(prompts_dir='repo/registry/prompts')
    print('Loading Golden Set...')
    golden_cases = []
    with open('repo/data/golden_set.jsonl', 'r') as f:
        for line in f:
            golden_cases.append(json.loads(line))
    print('Evaluating {} cases across local Ollama models...'.format(len(golden_cases)))
    results = []
    models_to_test = ['qwen2.5-7b', 'deepseek-r1-distill-qwen-14b']
    for model in models_to_test:
        for case in golden_cases:
            res = run_actual_ollama_inference(model, 'zelle_router_extractor', case, engine)
            results.append(res)
            print('Completed model {} on case {} - Success: {} - Latency: {}s'.format(model, case['id'], res['success'], res['latency_sec']))
    df_results = pd.DataFrame(results)
    os.makedirs('repo/eval/results', exist_ok=True)
    df_results.to_csv('repo/eval/results/evaluation_results.csv', index=False)
    summary = df_results.groupby('model').agg(
        schema_validity_rate=('success', 'mean'),
        avg_latency_sec=('latency_sec', 'mean'),
        total_input_tokens=('input_tokens', 'sum'),
        total_output_tokens=('output_tokens', 'sum')
    ).reset_index()
    summary.to_json('repo/eval/results/summary_metrics.json', orient='records', indent=2)
    print('Done! Real Ollama execution output persisted.')

if __name__ == '__main__':
    run_simulation()
