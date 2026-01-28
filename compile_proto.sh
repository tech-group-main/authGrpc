#!/bin/bash
# Скрипт для компиляции protobuf файлов

uv run python -m grpc_tools.protoc \
  --python_out=./grpc_core \
  --grpc_python_out=./grpc_core \
  --pyi_out=./grpc_core \
  --proto_path=./proto \
  ./proto/auth.proto

echo "✓ Protobuf файлы скомпилированы в src/pb2/"