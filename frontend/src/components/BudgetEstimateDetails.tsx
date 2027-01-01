import { Fragment, useState } from "react";
import type { BudgetOption } from "../lib/budget-estimate";
import { formatUsdCents } from "../lib/money";
import styles from "./BudgetPlanner.module.css";

export const officialSources = "Check official sources for visa, health and safety information.";

export const lodgingNote = "Lodging assumes a mid-range stay for your whole group, including estimated taxes and required fees. Check current rates for your dates before relying on this budget.";

export function budgetDifference(estimate: Pick<BudgetOption, "difference_cents" | "status">) {
  const difference = formatUsdCents(Math.abs(estimate.difference_cents));
  return estimate.status === "on" ? "On budget" : `${estimate.status === "under" ? "Under" : "Over"} budget by ${difference}`;
}

export function EstimateDetails({ estimate }: { estimate: BudgetOption }) {
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  return (
    <>
      <table className={styles.costs}>
        <caption>Estimated trip costs</caption>
        <thead><tr><th scope="col">Category</th><th scope="col">Amount</th><th scope="col">Basis</th></tr></thead>
        <tbody>
          {estimate.lines.map((line, index) => {
            const id = `budget-breakdown-${index}`;
            const open = Boolean(expanded[line.category]);
            const category = line.category === "Local transport" ? "Ground transport" : line.category;
            return (
              <Fragment key={line.category}>
                <tr>
                  <th scope="row">{category}</th>
                  <td>{formatUsdCents(line.amount_cents)}</td>
                  <td>
                    {line.basis}
                    <button type="button" className={styles.disclosure} aria-label={`Breakdown for ${category}`}
                      aria-controls={id} aria-expanded={open}
                      onClick={() => setExpanded({ ...expanded, [line.category]: !open })}>
                      Breakdown
                    </button>
                  </td>
                </tr>
                <tr id={id} hidden={!open}>
                  <td colSpan={3} className={styles.breakdown}>
                    <p>{line.explanation}</p>
                    <h3>Illustrative breakdown</h3>
                    <ul>{line.breakdown.map((item, itemIndex) => (
                      <li key={itemIndex}>{item.label} <strong>{formatUsdCents(item.amount_cents)}</strong></li>
                    ))}</ul>
                  </td>
                </tr>
              </Fragment>
            );
          })}
        </tbody>
        <tfoot>
          <tr><th scope="row">Estimated trip total</th><td>{formatUsdCents(estimate.total_cents)}</td><td>{estimate.label}</td></tr>
        </tfoot>
      </table>
      <p><strong>{budgetDifference(estimate)}</strong></p>
      <p>{lodgingNote}</p>
      <h3>Assumptions</h3>
      <ul>{estimate.assumptions.map((text, index) => <li key={index}>{text}</li>)}</ul>
      <h3>Not included</h3>
      <ul>
        {estimate.not_included.map((text, index) => <li key={index}>{text}</li>)}
        <li>{officialSources}</li>
      </ul>
    </>
  );
}
