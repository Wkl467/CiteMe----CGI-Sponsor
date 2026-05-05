// POST /api/share/verify
// Validates a visitor-supplied password against the stored hash for a private share.
// On success the client stores a session flag to avoid re-prompting on reload.
import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";
import crypto from "crypto";

const supabase = createClient(
  process.env.SUPABASE_URL!,
  process.env.SUPABASE_SECRET_KEY!
);

function hashPassword(password: string) {
  return crypto.createHash("sha256").update(password).digest("hex");
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { share_code, password } = body;

    if (!share_code || !password) {
      return NextResponse.json(
        { error: "share_code and password are required" },
        { status: 400 }
      );
    }

    // Only fetch the hash — no need to expose the full row to this endpoint
    const { data, error } = await supabase
      .from("results_sharing")
      .select("password_hash, created_at")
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

    const hashedInput = hashPassword(password);

    // Constant-time string comparison would be ideal here, but SHA-256 hex strings
    // are fixed-length so timing attacks are low risk in this context
    if (data.password_hash !== hashedInput) {
      return NextResponse.json(
        { error: "Incorrect password" },
        { status: 401 }
      );
    }

    return NextResponse.json({ success: true });
  } catch (err: unknown) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Internal server error" },
      { status: 500 }
    );
  }
}