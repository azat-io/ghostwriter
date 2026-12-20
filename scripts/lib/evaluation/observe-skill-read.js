const READ_COMMAND = /^(?:\/\S+\/)?(?:Get-Content|cat|head|sed|tail)\s/u
const NON_READ_COMMAND = /^(?:\/\S+\/)?(?:echo|find|grep|ls|printf|rg)\s/u
const SKILL_REFERENCE = /skills?\b|skill\.md/iu

export function observeSkillRead(commands, metadata) {
  let unknown
  for (let command of commands) {
    if (command.exitCode !== 0) {
      continue
    }
    let body = unwrapShell(command.command)
    let lines = command.output?.split(/\r?\n/u) ?? []
    let matches =
      lines.some(line => line.trim() === `name: ${metadata.name}`) &&
      lines.includes(metadata.firstHeading)
    let mentionsSkill = body.includes('SKILL.md')
    if (READ_COMMAND.test(body)) {
      if (mentionsSkill && matches) {
        return { evidence: command.command, observed: true }
      }
      continue
    }
    /**
     * Ignore searches and listings. Review the trace for unknown commands.
     */
    if (NON_READ_COMMAND.test(body)) {
      continue
    }
    if (mentionsSkill || matches) {
      unknown = command.command
    }
  }
  if (unknown) {
    return {
      evidence: `Unknown read method; inspect the trace before scoring activation: ${unknown}`,
      observed: null,
    }
  }
  return {
    evidence:
      'No supported successful read showed the skill name and first heading.',
    observed: false,
  }
}

export function commandRecord(commands) {
  /**
   * Reads of the skill would tell the grader which variant wrote the answer.
   */
  let visible = commands
    .map(command => ({ ...command, body: unwrapShell(command.command ?? '') }))
    .filter(command => command.body && !SKILL_REFERENCE.test(command.body))
  if (visible.length === 0) {
    return '(none)'
  }
  return visible
    .map(command => `- exit ${command.exitCode ?? 'unknown'}: ${command.body}`)
    .join('\n')
}

function unwrapShell(command) {
  let shell =
    /^(?:\/\S+\/)?(?:bash|sh|zsh) -(?:c|lc) (?<quote>["'])(?<body>[\s\S]*)\k<quote>$/u.exec(
      command.trim(),
    )
  return shell?.groups.body ?? command.trim()
}
