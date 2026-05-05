// GET /api/share/[share_code]
// Retrieves a shared result row by its code.
// The response includes a requiresPassword flag so the client can gate access
// without exposing the hash itself.
import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";

const supabase = createClient(
  process.env.SUPABASE_URL!,
  process.env.SUPABASE_SECRET_KEY!
);

export async function GET(
  req: NextRequest,
  { params }: { params: Promise<{ share_code: string }> }
) {
  // params is a Promise in Next.js App Router dynamic segments
  const { share_code } = await params;

  if (!share_code) {
    return NextResponse.json(
      { error: "No share_code provided" },
      { status: 400 }
    );
  }

  try {
    const { data, error } = await supabase
      .from("results_sharing")
      .select("*")
      .eq("share_code", share_code)
      .order("created_at", { ascending: false })
      .limit(1)
      .maybeSingle();

    if (error || !data) {
      return NextResponse.json(
        { error: "Share not found" },
        { status: 404 }
      );
    }

    return NextResponse.json({
      data,
      // Derived boolean so the client never receives the raw hash
      requiresPassword: !!data.password_hash,
    });
  } catch (err: unknown) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Internal server error" },
      { status: 500 }
    );
  }
}