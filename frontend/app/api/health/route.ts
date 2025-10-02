import { NextResponse } from 'next/server';

const VM_API_BASE = process.env.VM_API_BASE || 'http://localhost:8000';

export async function GET() {
  try {
    const response = await fetch(`${VM_API_BASE}/health`);
    const data = await response.json();
    
    return NextResponse.json(data, { status: response.status });
  } catch (error) {
    console.error('Health check failed:', error);
    return NextResponse.json(
      { error: 'Failed to connect to VM service' },
      { status: 500 }
    );
  }
}