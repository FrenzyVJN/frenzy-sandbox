import { NextRequest, NextResponse } from 'next/server';

const VM_API_BASE = process.env.VM_API_BASE || 'http://localhost:8000';

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const resolvedParams = await params;
    const vmId = resolvedParams.id;
    const response = await fetch(`${VM_API_BASE}/api/vms/${vmId}/start`, {
      method: 'POST',
    });
    
    if (!response.ok) {
      const errorData = await response.json();
      return NextResponse.json(errorData, { status: response.status });
    }
    
    const result = await response.json();
    return NextResponse.json(result);
  } catch (error) {
    console.error('Start VM API error:', error);
    return NextResponse.json(
      { error: 'Failed to start VM' },
      { status: 500 }
    );
  }
}
