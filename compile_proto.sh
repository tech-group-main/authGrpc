#!/bin/bash
# Скрипт для компиляции protobuf файлов

uv run python -m grpc_tools.protoc \
  --python_out=./src/grpc_core \
  --grpc_python_out=./src/grpc_core \
  --pyi_out=./src/grpc_core \
  --proto_path=./proto \
  ./proto/auth.proto

echo "✓ Protobuf файлы скомпилированы в src/pb2/"