"use client";

import { useEffect, useReducer, useRef } from "react";
import { allOverBudgetMessage, anywhereDetailAnswer, isMoneyReason, type AnywhereCard, type AnywhereReport } from "../lib/anywhere";
import { updateDetails, type DetailResult } from "../lib/anywhere-details";
import { destinationKey, failureMessage, incomplete, unavailable, type BudgetError } from "../lib/budget-estimate";
import { formatUsdCents } from "../lib/money";
import { budgetDifference, EstimateDetails, lodgingNote, officialSources } from "./BudgetEstimateDetails";
import styles from "./BudgetPlanner.module.css";
import shared from "./BudgetStarter.module.css";
import buttons from "./LinkButton.module.css";

const secondary = `${buttons.button} ${buttons.secondary}`;

function detailMessage(error: Extract<DetailResult, { kind: "failed" }>["error"]) {
  switch (error.code) {
    case "report_invalid": return "This destination search has expired. Start a new search to open breakdowns.";
    case "detail_exhausted": return "There are no more attempts for this breakdown. Start a new search to try again.";
    case "detail_in_progress": return "This breakdown is already loading. Wait a moment, then try again.";
    default: return failureMessage(error);
  }
}

export function AnywhereResults({ report, country, onChangeTrip, onSessionExpired }: {
  report: AnywhereReport;
  country: string | undefined;
  onChangeTrip: () => void;
  onSessionExpired: (error: BudgetError) => void;
}) {
  const [{ selected, results }, dispatch] = useReducer(updateDetails, { results: {} });
  const requests = useRef(new Map<number, AbortController>());
  const listHeading = useRef<HTMLHeadingElement>(null);
  const detailHeading = useRef<HTMLHeadingElement>(null);
  const cardButtons = useRef<Array<HTMLButtonElement | null>>([]);
  const returnFocus = useRef<number>(undefined);
  const card = report.options.find(({ option_index }) => option_index === selected);
  const current = selected === undefined ? undefined : results[selected];
  const detail = current?.kind === "loaded" ? current.estimate : undefined;
  const notice = allOverBudgetMessage(report);

  useEffect(() => {
    const active = requests.current;
    return () => { for (const controller of active.values()) controller.abort(); };
  }, []);

  useEffect(() => {
    if (detail) detailHeading.current?.focus();
    else if (selected === undefined && returnFocus.current !== undefined) {
      cardButtons.current[returnFocus.current]?.focus();
      returnFocus.current = undefined;
    } else if (selected === undefined) listHeading.current?.focus();
  }, [detail, selected]);

  async function open(entry: AnywhereCard, retry = false) {
    const index = entry.option_index;
    if (requests.current.has(index) || (results[index] && !retry)) {
      dispatch({ type: "select", index });
      return;
    }

    const controller = new AbortController();
    requests.current.set(index, controller);
    dispatch({ type: "start", index });
    let answer;
    try {
      const response = await fetch("/api/budget/anywhere/detail", {
        method: "POST", headers: { "content-type": "application/json" }, signal: controller.signal,
        body: JSON.stringify({ report_token: report.report_token, option_index: index }),
      });
      answer = anywhereDetailAnswer(response.status, await response.json()) ?? unavailable;
    } catch (error) {
      if (controller.signal.aborted) return;
      if (!(error instanceof TypeError || error instanceof SyntaxError)) throw error;
      answer = unavailable;
    } finally {
      requests.current.delete(index);
    }

    if (controller.signal.aborted) return;
    if ("code" in answer) {
      if (answer.code === "unauthenticated") onSessionExpired(answer);
      else dispatch({ type: "settle", index, result: { kind: "failed", error: answer } });
    } else if (destinationKey(answer.destination) !== destinationKey(entry.destination) ||
      answer.total_cents !== entry.total_cents || answer.difference_cents !== entry.difference_cents ||
      answer.status !== entry.status) {
      dispatch({ type: "settle", index, result: { kind: "failed", error: incomplete } });
    } else {
      dispatch({ type: "settle", index, result: { kind: "loaded", estimate: answer } });
    }
  }

  function back(index: number) {
    returnFocus.current = index;
    dispatch({ type: "back" });
  }

  return <>
    {detail && card ? <>
      <h2 ref={detailHeading} tabIndex={-1}>{card.destination}</h2>
      <button type="button" className={secondary} onClick={() => back(card.option_index)}>Back to destination options</button>
      <p>{detail.summary}</p>
      <EstimateDetails estimate={detail} />
    </> : <>
      <h2 ref={listHeading} tabIndex={-1}>{country ? `City options in ${country}` : "Your destination options"}</h2>
      <p>Your budget is {formatUsdCents(report.budget_cents)}.</p>
      <p>{lodgingNote}</p>
      <p role="note" className={styles.travelNote}>{report.options[0].label} {officialSources}</p>
      {notice && <p>{notice}</p>}
      <ul className={styles.options} role="list" aria-label="Destination estimates">
        {report.options.map((entry) => {
          const index = entry.option_index;
          const showReason = !isMoneyReason(entry.reason);
          const active = selected === index ? current : undefined;
          const error = active?.kind === "failed" ? active.error : undefined;
          const newSearch = error?.code === "report_invalid" || error?.code === "detail_exhausted";
          const canRetry = error && !newSearch && !(error.code === "provider_unavailable" && error.reason === "paused");
          return <li key={index} className={styles.anywhereCard}>
            <button type="button" className={styles.place} aria-labelledby={`place-${index}`}
              aria-describedby={showReason ? `price-${index} reason-${index}` : `price-${index}`}
              ref={(element) => { cardButtons.current[index] = element; }} onClick={() => void open(entry)}>
              <strong id={`place-${index}`}>{entry.destination}</strong>
              <span id={`price-${index}`}><b>{formatUsdCents(entry.total_cents)}</b> · {budgetDifference(entry)}</span>
              {showReason && <span id={`reason-${index}`}>{entry.reason}</span>}
            </button>
            <div role="status">{active?.kind === "pending" && <p>Loading breakdown for {entry.destination}…</p>}</div>
            {error && <p role="alert" className={shared.error}>{detailMessage(error)}</p>}
            {active && <div className={shared.actions}>
              {canRetry && <button type="button" className={secondary} onClick={() => {
                cardButtons.current[index]?.focus();
                void open(entry, true);
              }}>Try again</button>}
              {newSearch && <button type="button" className={secondary} onClick={onChangeTrip}>Start a new search</button>}
              <button type="button" className={secondary} onClick={() => back(index)}>{error ? "Close" : "Back to destination options"}</button>
            </div>}
          </li>;
        })}
      </ul>
    </>}
    <button type="button" className={secondary} onClick={onChangeTrip}>Change trip details</button>
  </>;
}
