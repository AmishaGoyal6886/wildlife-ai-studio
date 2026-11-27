"""Deploy the prepared image context to an owner-private, free CPU Docker Space."""
from pathlib import Path
import argparse
from huggingface_hub import HfApi, SpaceHardware, CommitOperationAdd
from prepare import prepare, ROOT

def deploy():
    prepare(check_only=True)
    api=HfApi()
    owner=api.whoami()['name']
    name=owner+'/wildlife-ai-studio'
    api.create_repo(name,repo_type='space',space_sdk='docker',private=True,space_hardware=SpaceHardware.CPU_BASIC,exist_ok=True)
    info=api.repo_info(name,repo_type='space')
    if not info.private:
        raise RuntimeError('Choose a new private Space before uploading the model assets.')
    runtime=api.get_space_runtime(name)
    for tier in [runtime.hardware,runtime.requested_hardware]:
        value=getattr(tier,'value',tier)
        if value is not None and str(value).lower().replace('_','-')!='cpu-basic':
            raise RuntimeError('CPU-basic hardware is required; paid hardware is not allowed.')
    files=[ROOT/f for f in ('Dockerfile','.dockerignore','README.md')]
    for dirname in ('backend','frontend','assets/model'):
        for f in (ROOT/dirname).rglob('*'):
            if f.is_file() and not {'node_modules','__pycache__','dist'}.intersection(f.parts):
                files.append(f)
    files.append(ROOT/'assets/perch_v2.onnx')
    api.create_commit(name,repo_type='space',commit_message='Deploy verified Wildlife AI studio',operations=[
        CommitOperationAdd(path_in_repo=f.relative_to(ROOT).as_posix(),path_or_fileobj=str(f)) for f in files])
    print(f"https://{owner}-{name.split('/',1)[1]}.hf.space")

if __name__=='__main__':deploy()
