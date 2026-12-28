// The model in the browser: the trees that scikit-learn learned, and what each detail adds to the bill.
// A tree is a leaf (dollars), or [column, threshold, share of people on the left, left, right].
const DETAILS = ["sex", "smoker", "region", "age", "bmi", "children"]
const DETAIL_OF = [0, 1, 2, 2, 2, 3, 4, 5] // the model has 8 columns: the region takes three

function columns(p) {
  const row = [p.sex === "male", p.smoker === "yes", ...["northwest", "southeast", "southwest"].map(r => p.region === r), p.age, p.bmi, p.children]
  return row.map(v => Math.fround(+v)) // scikit-learn compares 32-bit numbers
}

// The average bill when only some details are known: one bit of `known` per detail
function average(tree, row, known) {
  if (typeof tree === "number") return tree
  const [column, threshold, share, left, right] = tree
  if (known >> DETAIL_OF[column] & 1) return average(row[column] <= threshold ? left : right, row, known)
  return share * average(left, row, known) + (1 - share) * average(right, row, known)
}

const billFor = (model, row, known) => model.trees.reduce((sum, tree) => sum + average(tree, row, known), model.start)
const estimate = (model, person) => billFor(model, columns(person), 63)

// Shapley values: what a detail adds, averaged over every order in which the six could be told
const WEIGHT = [1 / 6, 1 / 30, 1 / 60, 1 / 60, 1 / 30, 1 / 6]
function itemize(model, person) {
  const row = columns(person), bills = Array.from({ length: 64 }, (_, known) => billFor(model, row, known))
  const size = known => [...known.toString(2)].filter(b => b === "1").length
  const lines = DETAILS.map((_, d) => bills.reduce((sum, bill, known) => known >> d & 1 ? sum : sum + WEIGHT[size(known)] * (bills[known | 1 << d] - bill), 0))
  return { average: bills[0], lines, total: bills[63] }
}

// Whole dollars that still add up to the total, as on a real receipt
function wholeDollars({ average, lines, total }) {
  const exact = [average, ...lines], whole = exact.map(Math.floor), missing = Math.round(total) - whole.reduce((a, b) => a + b)
  exact.map((v, i) => [v - whole[i], i]).sort((a, b) => b[0] - a[0]).slice(0, missing).forEach(([, i]) => whole[i]++)
  return { average: whole[0], lines: whole.slice(1), total: Math.round(total) }
}
