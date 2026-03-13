import { redirect } from "next/navigation";

// Root page — redirect to dashboard (auth handled client-side)
export default function Home() {
  redirect("/dashboard");
}
