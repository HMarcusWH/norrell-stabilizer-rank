use std::{env,fs};
use riemann_encabulator_theorems::{conjecture, verify, verify_minimal};
fn row(s: &str) -> Vec<i128> { s.split(',').map(|x|x.trim().parse().unwrap()).collect() }
fn main() -> Result<(),Box<dyn std::error::Error>> {
  let args:Vec<_>=env::args().collect();
  let text=fs::read_to_string(&args[1])?;
  let mut ls=text.lines();
  let n:usize=ls.next().unwrap().parse()?;
  let a:Vec<_>=(0..n).map(|_|row(ls.next().unwrap())).collect();
  let c=row(ls.next().unwrap()); let x=row(ls.next().unwrap()); let samples=row(ls.next().unwrap());
  let taps=conjecture(&samples,8)?.ok_or("no law found")?;
  let proved=verify(&a,&c,&x,&taps)?;
  let minimal=verify_minimal(&a,&c,&x,&taps)?;
  let mut bad=taps.clone(); bad[0]+=1;
  let rejected=!verify(&a,&c,&x,&bad)?;
  println!("{{\"taps\":{:?},\"verified\":{},\"minimal\":{},\"corrupted_law_rejected\":{}}}",taps,proved,minimal,rejected);
  if !proved || !minimal || !rejected { return Err("qualification failed".into()); }
  Ok(())
}
