const formatter = new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:2});
export const money=minor => formatter.format(minor / 100);
export const categories=['Salary','Freelance','Housing','Food','Transport','Health','Education','Shopping','Utilities','Entertainment','Other'];
export const expenseCategories=categories.filter(c=>!['Salary','Freelance'].includes(c));

export function parseMinor(value) {
  if (!/^\d+(\.\d{1,2})?$/.test(value)) throw new Error('Enter a positive amount with at most two decimal places.');
  const [major,fraction='']=value.split('.');
  const minor=Number(major)*100+Number(fraction.padEnd(2,'0'));
  if (!Number.isSafeInteger(minor)||minor<1||minor>100000000000) throw new Error('Amount is outside the supported range.');
  return minor;
}

export function localDate() {
  const now=new Date();
  return now.getFullYear()+'-'+String(now.getMonth()+1).padStart(2,'0')+'-'+String(now.getDate()).padStart(2,'0');
}
