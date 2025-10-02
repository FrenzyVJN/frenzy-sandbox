import { NextRequest, NextResponse } from 'next/server';

const VM_API_BASE = process.env.VM_API_BASE || 'http://localhost:8000';

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const resolvedParams = await params;
    const vmId = resolvedParams.id;
    const response = await fetch(`${VM_API_BASE}/api/vms/${vmId}`);
    
    if (!response.ok) {
      const errorData = await response.json();
      return NextResponse.json(errorData, { status: response.status });
    }
    
    const vm = await response.json();
    return NextResponse.json(vm);
  } catch (error) {
    console.error('Failed to fetch VM details:', error);
    return NextResponse.json(
      { error: 'Failed to fetch VM details' },
      { status: 500 }
    );
  }
}

export async function DELETE(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const resolvedParams = await params;
    const vmId = resolvedParams.id;
    const response = await fetch(`${VM_API_BASE}/api/vms/${vmId}`, {
      method: 'DELETE',
    });
    
    if (!response.ok) {
      const errorData = await response.json();
      return NextResponse.json(errorData, { status: response.status });
    }
    
    const result = await response.json();
    return NextResponse.json(result);
  } catch (error) {
    console.error('Failed to delete VM:', error);
    return NextResponse.json(
      { error: 'Failed to delete VM' },
      { status: 500 }
    );
  }
}