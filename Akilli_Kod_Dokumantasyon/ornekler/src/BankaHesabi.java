public class BankaHesabi {
    private final String sahip;
    private double bakiye;

    public BankaHesabi(String sahip, double bakiye) {
        this.sahip = sahip;
        this.bakiye = bakiye;
    }

    public void paraYatir(double miktar) {
        if (miktar <= 0) {
            throw new IllegalArgumentException("Miktar pozitif olmalı");
        }
        bakiye += miktar;
    }

    public boolean paraCek(double miktar) {
        if (miktar <= 0 || miktar > bakiye) {
            return false;
        }
        bakiye -= miktar;
        return true;
    }

    public double getBakiye() {
        return bakiye;
    }

    public static void main(String[] args) {
        BankaHesabi hesap = new BankaHesabi("Deneme", 100);
        hesap.paraYatir(50);
        System.out.println(hesap.paraCek(30) + " " + hesap.getBakiye());
    }
}
