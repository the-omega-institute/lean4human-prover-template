include!("copier/verification/install_target.rs");

#[verifier::external]
fn host_inputs() -> [&'static [u8]; 14] {
    [
        include_bytes!("../install-tools.sh"),
        include_bytes!("check-copier.py"),
        include_bytes!("../../lean/engineering/paper_workflows.py"),
        include_bytes!("../../.github/workflows/paper-proof.yml"),
        include_bytes!("../../.github/workflows/paper-publish.yml"),
        include_bytes!("../../.github/roadmap.cjs"),
        include_bytes!("../../.config/mise/conf.d/selected-chrono-harness.toml"),
        include_bytes!("copier/selected-chrono-harness.toml.jinja"),
        include_bytes!("copier/release-tool-step.jinja"),
        include_bytes!("../../.github/workflows/stable-dependencies.yml"),
        include_bytes!("../../tools/ci/harness_release.py"),
        include_bytes!("../../tools/tbook/template.py"),
        include_bytes!("../../tools/tests/test_stable_dependencies.py"),
        include_bytes!("../../.github/workflows/dependabot-auto-merge.yml"),
    ]
}
