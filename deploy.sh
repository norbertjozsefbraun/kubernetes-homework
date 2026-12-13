#!/usr/bin/env bash
set -e

RELEASE=webapp
NAMESPACE=r89ty7

if ! command -v helm >/dev/null; then
  echo "ERROR: Helm is not installed." >&2
  exit 1
fi

# Installs the release if it does not exist, upgrades it if it does
helm upgrade --install "$RELEASE" ./helm/webapp --namespace "$NAMESPACE" --create-namespace --wait

helm status "$RELEASE" --namespace "$NAMESPACE"
