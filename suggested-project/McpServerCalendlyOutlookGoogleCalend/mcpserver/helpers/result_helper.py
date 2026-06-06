class ResultHelper:
    from mcpserver.executor.result_executor import ExecutionResult, Status
    @staticmethod
    def unwrap_result(execution: ExecutionResult) -> dict:
        """
        Converte ExecutionResult tipado para dict no formato esperado pelo MCP.
        
        Problemas que resolve:
        - Padroniza formato de resposta para cliente MCP
        - Remove complexidade de verificar status da Tool
        - Garante contrato consistente de erro/sucesso
        - Isola lógica de formatação do executor
        """
        if execution.is_success():
            return execution.result
            
        # Formato padronizado de erro para o cliente
        return {
            "error": execution.status,
            "details": execution.get_error_details()
        }