from typing import Any
from mcpserver.executor.result_executor import ExecutionResult


class BaseExecutor:
    """
    Executor central responsável por orquestrar a execução das actions.

    Ele separa explicitamente dois fluxos:
    - Execução base: não conhece sampling
    - Execução com sampling: executa tool + cadeia de sampling
    """

    # ============================================================
    # 1️⃣ EXECUÇÃO BASE (SEM SAMPLING)
    # ============================================================
    @staticmethod
    async def _execute_base(ctx, action, domain_params) -> Any:
        """
        Executa o fluxo determinístico da action.

        Esse método:
        - NÃO sabe o que é sampling
        - NÃO formata retorno
        - NÃO trata exceções (quem trata é o router)

        Ele apenas executa:
        guardrails → policies → elicitation → tool_fn
        """

        # ----------------------------
        # Guardrails
        # ----------------------------
        # Guardrails são validações fortes.
        # Se algo estiver errado, DEVEM lançar exceção.
        for name, guard in action.guardrails:
            # Cada guard recebe o contexto e os parâmetros da action
            guard(ctx, domain_params)

        # ----------------------------
        # Policies
        # ----------------------------
        # Policies são regras de negócio.
        # Diferente dos guardrails, elas retornam True/False.
        for name, policy in action.policies:
            # Se a policy falhar, a execução é bloqueada
            if not policy(ctx, domain_params):
                raise RuntimeError(f"Blocked by policy: {name}")

        # ----------------------------
        # Elicitation
        # ----------------------------
        # Elicitation representa confirmações do usuário.
        # Ex: "Você confirma essa ação?"
        if getattr(action, "elicitation", None):
            # Pode haver mais de uma confirmação
            for elicitation_fn in action.elicitation:
                confirmado = await elicitation_fn(ctx, domain_params)

                # Se o usuário não confirmar, a ação é cancelada
                if not confirmado:
                    raise RuntimeError("Ação cancelada pelo usuário")

        # ----------------------------
        # Tool determinística
        # ----------------------------
        # Executa a função principal da action.
        # Retorna qualquer coisa (dict, list, str, etc).
        return await action.tool_fn(ctx, **domain_params)

    # ============================================================
    # 2️⃣ EXECUÇÃO COM SAMPLING
    # ============================================================
    @staticmethod
    async def _execute_with_sampling(ctx, action, domain_params) -> Any:
        """
        Executa o fluxo completo com sampling.

        Diferença crítica:
        - ctx é obrigatório
        - o resultado da tool passa por uma cadeia de sampling
        """

        # Sampling SEM contexto não faz sentido,
        # pois depende do estado da conversa / LLM.
        if ctx is None:
            raise RuntimeError("Sampling requer Context válido (ctx)")

        # ----------------------------
        # Execução base primeiro
        # ----------------------------
        # Reaproveita TODA a lógica da execução base
        result_tool = await BaseExecutor._execute_base(
            ctx, action, domain_params
        )

        # ----------------------------
        # Sampling em cadeia
        # ----------------------------
        # Cada sampling recebe:
        # - o contexto (ctx)
        # - o resultado anterior
        for sampling_fn in action.sampling:
            result_tool = await sampling_fn(ctx, result_tool)

        # Retorna o resultado final após todos os samplings
        return result_tool

    # ============================================================
    # 3️⃣ ROUTER (MÉTODO PÚBLICO)
    # ============================================================
    @staticmethod
    async def execute_action(ctx, action, domain_params) -> ExecutionResult:
        """
        Método público do executor.

        Responsabilidades:
        - Decidir se a action usa sampling ou não
        - Executar o fluxo correto
        - Capturar exceções
        - Retornar ExecutionResult (contrato único)
        """

        try:
            # --------------------------------
            # getattr(action, "sampling", None)
            # --------------------------------
            # Verifica dinamicamente se a action possui atributo "sampling".
            #
            # Por que usar getattr?
            # - Algumas actions NÃO possuem sampling
            # - Evita AttributeError
            # - Permite actions simples sem acoplamento
            if getattr(action, "sampling", None):
                # Se existir sampling, executa o fluxo com sampling
                result = await BaseExecutor._execute_with_sampling(
                    ctx, action, domain_params
                )
            else:
                # Caso contrário, executa apenas o fluxo base
                result = await BaseExecutor._execute_base(
                    ctx, action, domain_params
                )

            # Se tudo deu certo, retorna sucesso
            return ExecutionResult(
                status="success",
                result=result
            )

        except Exception as exc:
            # Qualquer erro é capturado aqui
            # e convertido em um ExecutionResult de erro
            return ExecutionResult(
                status="error",
                reason=str(exc)
            )
