class Macprefs < Formula
  include Language::Python::Virtualenv

  desc "Backup and Restore your Mac System and App Preferences"
  homepage "https://github.com/Shahfarzane/macprefs"
  url "https://github.com/Shahfarzane/macprefs/releases/download/v2.1.1/macprefs-2.1.1.tar.gz"
  sha256 "c83dd4a44a921277c0fbb2911a3b01128eae2cd7ee2cc88c126a24e311aaaa87"

  depends_on "python"
  depends_on "rsync"

  resource "simple-term-menu" do
    url "https://files.pythonhosted.org/packages/source/s/simple-term-menu/simple_term_menu-1.6.6.tar.gz"
    sha256 "9813d36f5749d62d200a5599b1ec88469c71378312adc084c00c00bfbb383893"
  end

  def install
    virtualenv_install_with_resources
  end

  test do
    system "#{bin}/macprefs", "--help"
    system "#{bin}/mp", "--help"
  end
end
