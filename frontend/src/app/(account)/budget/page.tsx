import type { Metadata } from "next";
import { BudgetPlanner } from "../../../components/BudgetPlanner";

export const metadata: Metadata = { title: "Get an AI trip estimate" };

export default function BudgetPage(): React.ReactElement {
  return <BudgetPlanner />;
}
