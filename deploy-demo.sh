#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export AWS_PAGER=""
region="${1:-ap-south-1}"
stack="blanket-run-demo"
account="$(aws sts get-caller-identity --query Account --output text --region "$region")"
bucket="blanket-run-deploy-${account}-${region}"

aws cloudformation validate-template --template-body file://template-demo.yaml --region "$region" >/dev/null
if ! aws s3api head-bucket --bucket "$bucket" --expected-bucket-owner "$account" --region "$region" 2>/dev/null; then
  if [[ "$region" == "us-east-1" ]]; then
    aws s3api create-bucket --bucket "$bucket" --region "$region"
  else
    aws s3api create-bucket --bucket "$bucket" --region "$region" \
      --create-bucket-configuration "LocationConstraint=$region"
  fi
fi
aws s3api put-public-access-block --bucket "$bucket" --expected-bucket-owner "$account" --region "$region" \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws cloudformation package --template-file template-demo.yaml --s3-bucket "$bucket" \
  --s3-prefix code --output-template-file packaged-demo.yaml --region "$region"
aws cloudformation deploy --template-file packaged-demo.yaml --stack-name "$stack" \
  --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset --region "$region"
url="$(aws cloudformation describe-stacks --stack-name "$stack" --region "$region" \
  --query 'Stacks[0].Outputs[?OutputKey==`DemoUrl`].OutputValue | [0]' --output text)"
curl --fail --silent --show-error --retry 3 "$url" >/dev/null
printf 'Blanket Run demo: %s\n' "$url"
