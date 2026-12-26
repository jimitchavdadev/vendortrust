export interface Supplier {
  id: number;
  code: string;
  name: string;
  category: string;
  country: string;
  compliance_verified: boolean;
  reliability_score: number;
  risk_tier: string;
}

export async function vendorReq<T>(api: string, token: string | null, path: string, opts: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(`${api}${path}`, { ...opts, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    const detail = Array.isArray(err.detail) ? err.detail.map((d: any) => d.msg).join(', ') : err.detail;
    throw new Error(detail || 'Request failed');
  }
  return res.json();
}
