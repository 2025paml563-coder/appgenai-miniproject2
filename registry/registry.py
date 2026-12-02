import os
import yaml

class PromptRegistryEngine:
    def __init__(self, prompts_dir: str = "repo/registry/prompts"):
        self.prompts_dir = prompts_dir
        self.prompts = {}
        self._load_prompts()

    def _load_prompts(self):
        for file in os.listdir(self.prompts_dir):
            if file.endswith(".yaml"):
                filepath = os.path.join(self.prompts_dir, file)
                with open(filepath, "r") as f:
                    data = yaml.safe_load(f)
                    prompt_id = data["id"]
                    self.prompts[prompt_id] = data

    def get_prompt(self, prompt_id: str, version: str, model_name: str) -> dict:
        if prompt_id not in self.prompts:
            raise ValueError(f"Prompt {prompt_id} not loaded in registry.")
        prompt_meta = self.prompts[prompt_id]
        if prompt_meta["version"] != version:
            raise ValueError(f"Version {version} not available for {prompt_id}.")

        template = prompt_meta["template"]
        params = prompt_meta["default_params"].copy()
        if "model_variants" in prompt_meta and model_name in prompt_meta["model_variants"]:
            params.update(prompt_meta["model_variants"][model_name])

        return {
            "id": prompt_id,
            "version": version,
            "template": template,
            "params": params,
            "owner": prompt_meta["owner"]
        }
