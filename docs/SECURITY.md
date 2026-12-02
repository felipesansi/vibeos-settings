# Segurança

- O MVP executa apenas consultas locais de leitura.
- Não usa shell para concatenar comandos fornecidos pelo usuário.
- Não solicita nem armazena senhas.
- Nenhuma configuração privilegiada é alterada nesta versão.
- Recursos administrativos futuros devem usar Polkit e solicitar autorização no momento da ação.
- Um recurso só deve aparecer como disponível quando houver evidência de suporte no sistema.
