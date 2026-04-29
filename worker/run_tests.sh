#!/bin/bash

# Script para ejecutar los tests dentro del contenedor de la API.
# Se usa en el contenedor para correr pytest sobre los tests existentes.

set -e

echo "Ejecutando tests..."
pytest app/tests/ -v --tb=short --cov=app --cov-report=term-missing
