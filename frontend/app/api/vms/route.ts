import { NextRequest, NextResponse } from 'next/server';

const VM_API_BASE = process.env.VM_API_BASE || 'http://localhost:8000';

export async function GET() {
  try {
    const response = await fetch(`${VM_API_BASE}/api/vms`);
    
    if (!response.ok) {
      throw new Error(`VM API responded with status ${response.status}`);
    }
    
    const vms = await response.json();
    return NextResponse.json(vms);
  } catch (error) {
    console.error('Failed to fetch VMs:', error);
    return NextResponse.json(
      { error: 'Failed to fetch VMs from service' },
      { status: 500 }
    );
  }
}

export async function POST() {
  try {
    const response = await fetch(`${VM_API_BASE}/api/vms`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    if (!response.ok) {
      const errorData = await response.json();
      return NextResponse.json(errorData, { status: response.status });
    }
    
    const newVM = await response.json();
    return NextResponse.json(newVM, { status: 201 });
  } catch (error) {
    console.error('Failed to create VM:', error);
    return NextResponse.json(
      { error: 'Failed to create VM' },
      { status: 500 }
    );
  }
}