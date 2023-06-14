export WANDB_DISABLED="true"
export CUDA_VISIBLE_DEVICES="2,3,7"
export DS_SKIP_CUDA_CHECK=1
export CUDA_LAUNCH_BLOCKING=1

export timestamp=`date +%Y-%m-%d_%H-%M-%S`
export model_name='falcon-40b-instruct-4bit'
export weights="./gptq_model-4bit--1g.safetensors"
export dataset="/home/users/chintan/data/PM-Kisan/Golden_records_grievances_Updated.json"
export data_type="alpaca"
export backend="cuda"
export lora_out_dir="./falcon-40b-instruct-4bit-alpaca/"
export epochs=1


# RuntimeError: The NVIDIA driver on your system is too old (found version 11070). Please update your GPU driver by downloading and installing a new version from the URL: http://www.nvidia.com/Download/index.aspx Alternatively, go to: https://pytorch.org to install a PyTorch version that has been compiled with your version of the CUDA driver
# AttributeError: module 'triton.compiler' has no attribute 'OutOfResources'

python falcontune/run.py finetune \
    --model $model_name \
    --weights $weights \
    --dataset $dataset \
    --data_type $data_type \
    --lora_out_dir $lora_out_dir \
    --mbatch_size 1 \
    --batch_size 2 \
    --epochs $epochs \
    --lr 3e-4 \
    --cutoff_len 256 \
    --lora_r 8 \
    --lora_alpha 16 \
    --lora_dropout 0.05 \
    --warmup_steps 5 \
    --save_steps 50 \
    --save_total_limit 3 \
    --logging_steps 5 \
    --target_modules '["query_key_value"]' \
    --backend $backend \
    # --fp16


# Finetune on the dataset
# falcontune finetune \
#     --model=$model_name \
#     --weights=$weights \
#     --dataset=$dataset \
#     --data_type=$data_type \
#     --lora_out_dir=$lora_out_dir \
#     --mbatch_size=1 \
#     --batch_size=2 \
#     --epochs=$epochs \
#     --lr=3e-4 \
#     --cutoff_len=256 \
#     --lora_r=8 \
#     --lora_alpha=16 \
#     --lora_dropout=0.05 \
#     --warmup_steps=5 \
#     --save_steps=50 \
#     --save_total_limit=3 \
#     --logging_steps=5 \
#     --target_modules='["query_key_value"]' \
#     --backend=$backend \
#     --fp16