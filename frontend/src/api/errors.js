export class ApiError extends Error {
  constructor(status, problem = {}) {
    const message = problem.detail ?? problem.title ?? `HTTP ${status}`;
    super(message);
    this.status = status;
    this.detail = problem.detail;
    this.type = problem.type;
    this.requestId = problem.request_id;
  }

  get userMessage() {
    return this.detail ?? this.message ?? 'Что-то пошло не так';
  }
}

export class ContractError extends Error {
  constructor(schemaName, violations) {
    super(`Response does not match schema ${schemaName}`);
    this.schemaName = schemaName;
    this.violations = violations;
  }

  get userMessage() {
    return 'Сервер прислал данные в неожиданном виде.';
  }
}
