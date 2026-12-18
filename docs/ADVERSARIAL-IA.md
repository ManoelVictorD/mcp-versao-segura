# Frente adversarial de IA — mcp-versao-segura

Superfície de IA/agente/MCP presente. Classes cobertas no CI
(`scripts/adversarial-ia-check.mjs`, workflow adversarial-ia):
injeção direta/indireta e jailbreak (entrada tratada como não
confiável, validação declarada), exfiltração via modelo (sem segredo
em log/contexto), abuso de ferramentas (sem eval/shell com
concatenação, allowlist), SSRF via agente (guarda/allowlist quando há
fetch), saída sem validação (schema/validador) e custo/DoS (limites
de tamanho declarados). Corpus de payloads vive nos testes do repo;
guardrail removido reprova o CI.
