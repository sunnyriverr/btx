use std::{env, process::{Command, Stdio}};

#[cfg(candidate)]
mod btxd_start;

fn main() {
    let mut args = env::args_os().skip(1);
    let binary = args.next().unwrap();
    let mut child = Command::new(binary).args(args)
        .stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null()).spawn().unwrap();
    let pid = child.id();

    #[cfg(candidate)]
    if let Some(status) = btxd_start::observe_exit(&mut child).unwrap() {
        if !status.success() {
            println!("FAILED {pid} {status}");
            return;
        }
    }
    println!("SUCCEEDED {pid} readiness unobserved");
}
