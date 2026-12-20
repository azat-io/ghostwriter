/**
 * Preserve the snake_case field names used in suite files.
 *
 * @param {string} name - JSON key such as `expected_output`.
 * @param {unknown} value - Test value, including invalid inputs.
 * @returns {object} Field to spread into a fixture.
 */
export function suiteField(name, value) {
  return { [name]: value }
}
