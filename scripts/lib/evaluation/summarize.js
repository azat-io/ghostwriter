import { parseGrade } from './parse-grade.js'

export function summarize(results, { planned = {} } = {}) {
  let groups = {}
  for (let [variant, plan] of Object.entries(planned)) {
    if (
      !Number.isSafeInteger(plan.runs) ||
      plan.runs < 0 ||
      !Number.isSafeInteger(plan.expectations) ||
      plan.expectations < 0
    ) {
      throw new Error(`Invalid planned metrics for variant: ${variant}`)
    }
    groups[variant] = summaryGroup()
  }
  for (let result of results) {
    groups[result.variant] ??= summaryGroup()
    let group = groups[result.variant]
    let completed = result.status === 'completed'
    let grade = qualityGrade(result)
    group.total++
    if (completed) {
      group.completed++
    }
    if (completed && (grade || result.trigger)) {
      group.graded++
      let verdict = grade ? grade.pass : result.trigger.pass
      if (verdict === true) {
        group.passed++
      } else {
        group.failed++
      }
    } else if (completed) {
      group.ungraded++
    }
    if (!completed) {
      group.failed++
      if (result.status === 'grading_failed') {
        group.gradingErrors++
      } else {
        group.infrastructureErrors++
      }
    }
    if (grade) {
      group.availableGrades++
      if (
        grade.factualIntegrity?.pass === false ||
        grade.scope?.pass === false ||
        grade.expectations?.some(check => check.pass === false)
      ) {
        group.qualityFailed++
      }
    }
    let expectedCount = null
    if (
      Number.isSafeInteger(result.expectationCount) &&
      result.expectationCount >= 0
    ) {
      expectedCount = result.expectationCount
    } else if (Array.isArray(grade?.expectations)) {
      expectedCount = grade.expectations.length
    }
    let regression =
      Boolean(grade) ||
      (expectedCount === null ? !result.trigger : expectedCount > 0)
    if (regression) {
      group.factualIntegrity.total++
      group.scope.total++
      if (expectedCount === null) {
        group.expectations.unknownTotalRuns++
      } else {
        group.expectations.total += expectedCount
      }
      countVerdict(group.factualIntegrity, grade?.factualIntegrity)
      countVerdict(group.scope, grade?.scope)
      let indexes = new Set()
      let checks = grade?.expectations
      if (checks) {
        for (let check of checks) {
          if (
            !Number.isSafeInteger(check.index) ||
            check.index < 0 ||
            check.index >= expectedCount ||
            indexes.has(check.index)
          ) {
            continue
          }
          indexes.add(check.index)
          countVerdict(group.expectations, check)
        }
      }
      for (let dimension of ['clarity', 'order', 'economy', 'voice']) {
        let score = grade?.readability?.[dimension]?.score
        if (Number.isSafeInteger(score) && score >= 0 && score <= 2) {
          group.readability[dimension].push(score)
        }
      }
    }
    group.failedAttempts += result.failedAttempts?.length ?? 0
    collectUsage(group, result)
    collectUsage(group.grader, result.gradingRun)
  }
  for (let [variant, group] of Object.entries(groups)) {
    let plan = planned[variant]
    group.selected = Math.max(group.total, plan?.runs ?? 0)
    /**
     * Track the share of runs that pass every check alongside per-check scores.
     */
    group.passRate = group.graded ? group.passed / group.selected : null
    let { expectations } = group
    expectations.total = Math.max(expectations.total, plan?.expectations ?? 0)
    if (plan) {
      expectations.unknownTotalRuns = 0
    }
    let available =
      expectations.passed + expectations.failed + expectations.notAssessed
    expectations.missing = expectations.total - available
    expectations.availablePassRate =
      available ? expectations.passed / available : null
    let knownTotal =
      expectations.unknownTotalRuns === 0 && expectations.total > 0
    expectations.passRate =
      knownTotal && group.availableGrades ?
        expectations.passed / expectations.total
      : null
    expectations.coverage = knownTotal ? available / expectations.total : null
    for (let field of ['factualIntegrity', 'scope']) {
      let counter = group[field]
      counter.total = Math.max(
        counter.total,
        plan?.expectations > 0 ? plan.runs : 0,
      )
      counter.missing =
        counter.total - counter.passed - counter.failed - counter.notAssessed
    }
    for (let dimension of ['clarity', 'order', 'economy', 'voice']) {
      group.readability[dimension] = sampleMean(group.readability[dimension])
    }
    for (let target of [group, group.grader]) {
      for (let field of ['durationMs', 'inputTokens', 'outputTokens']) {
        target[field] = sampleMean(target[field])
      }
    }
  }
  return groups
}

function summaryGroup() {
  return {
    readability: { clarity: [], economy: [], order: [], voice: [] },
    grader: { outputTokens: [], inputTokens: [], durationMs: [] },
    expectations: { ...verdictCounter(), unknownTotalRuns: 0 },
    factualIntegrity: verdictCounter(),
    infrastructureErrors: 0,
    scope: verdictCounter(),
    availableGrades: 0,
    failedAttempts: 0,
    outputTokens: [],
    gradingErrors: 0,
    qualityFailed: 0,
    inputTokens: [],
    durationMs: [],
    completed: 0,
    ungraded: 0,
    graded: 0,
    passed: 0,
    failed: 0,
    total: 0,
  }
}

function collectUsage(target, result) {
  if (Number.isFinite(result?.durationMs)) {
    target.durationMs.push(result.durationMs)
  }
  /**
   * Codex reports usage with its own snake_case keys.
   */
  for (let [field, key] of [
    ['inputTokens', 'input_tokens'],
    ['outputTokens', 'output_tokens'],
  ]) {
    if (Number.isFinite(result?.usage?.[key])) {
      target[field].push(result.usage[key])
    }
  }
}

function qualityGrade(result) {
  if (result.status === 'completed') {
    return result.grade
  }
  if (
    result.status !== 'cleanup_failed' ||
    result.writerStatus !== 'completed' ||
    result.gradingRun?.status !== 'completed' ||
    !result.grade
  ) {
    return null
  }
  try {
    return parseGrade(JSON.stringify(result.grade), result.expectationCount)
  } catch {
    return null
  }
}

function countVerdict(counter, verdict) {
  switch (verdict?.pass) {
    case true:
      counter.passed++
      break
    case false:
      counter.failed++
      break
    case null:
      counter.notAssessed++
      break
  }
}

function sampleMean(values) {
  return {
    mean:
      values.length > 0 ?
        values.reduce((total, value) => total + value, 0) / values.length
      : null,
    samples: values.length,
  }
}

function verdictCounter() {
  return { notAssessed: 0, missing: 0, passed: 0, failed: 0, total: 0 }
}
