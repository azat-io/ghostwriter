export function gradingSchema(count) {
  let verdict = {
    properties: {
      pass: { type: ['boolean', 'null'] },
      evidence: { type: 'string' },
    },
    required: ['pass', 'evidence'],
    additionalProperties: false,
    type: 'object',
  }
  return {
    properties: {
      readability: {
        properties: Object.fromEntries(
          ['clarity', 'order', 'economy', 'voice'].map(dimension => [
            dimension,
            {
              properties: {
                score: { type: 'integer', minimum: 0, maximum: 2 },
                evidence: { type: 'string' },
              },
              required: ['score', 'evidence'],
              additionalProperties: false,
              type: 'object',
            },
          ]),
        ),
        required: ['clarity', 'order', 'economy', 'voice'],
        additionalProperties: false,
        type: 'object',
      },
      expectations: {
        items: {
          properties: {
            index: { maximum: count - 1, type: 'integer', minimum: 0 },
            pass: { type: ['boolean', 'null'] },
            evidence: { type: 'string' },
          },
          required: ['index', 'pass', 'evidence'],
          additionalProperties: false,
          type: 'object',
        },
        minItems: count,
        maxItems: count,
        type: 'array',
      },
      factualIntegrity: verdict,
      scope: verdict,
    },
    required: ['expectations', 'factualIntegrity', 'scope', 'readability'],
    additionalProperties: false,
    type: 'object',
  }
}

export function parseGrade(response, count) {
  let grade = JSON.parse(response)
  if (
    !Array.isArray(grade.expectations) ||
    grade.expectations.length !== count
  ) {
    throw new Error('The grader did not assess every expectation')
  }
  let indexes = new Set()
  for (let check of grade.expectations) {
    if (
      !Number.isSafeInteger(check.index) ||
      check.index < 0 ||
      check.index >= count ||
      indexes.has(check.index)
    ) {
      throw new Error(
        'The grader returned invalid or repeated expectation indexes',
      )
    }
    indexes.add(check.index)
    validateVerdict(check)
  }
  validateVerdict(grade.factualIntegrity)
  validateVerdict(grade.scope)
  for (let dimension of ['clarity', 'order', 'economy', 'voice']) {
    let assessment = grade.readability?.[dimension]
    if (
      !Number.isSafeInteger(assessment?.score) ||
      assessment.score < 0 ||
      assessment.score > 2 ||
      typeof assessment.evidence !== 'string' ||
      !assessment.evidence.trim()
    ) {
      throw new Error(
        `The grader returned an invalid readability assessment: ${dimension}`,
      )
    }
  }
  grade.pass =
    grade.factualIntegrity.pass === true &&
    grade.scope.pass === true &&
    grade.expectations.every(check => check.pass === true)
  return grade
}

function validateVerdict(value) {
  if (
    (typeof value?.pass !== 'boolean' && value?.pass !== null) ||
    typeof value?.evidence !== 'string' ||
    !value.evidence.trim()
  ) {
    throw new Error('Each grading check needs a boolean verdict and evidence')
  }
}
