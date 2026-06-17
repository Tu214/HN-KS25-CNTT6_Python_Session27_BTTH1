
import abc

class BaseAccount(abc.ABC):
    """
    Lớp trừu tượng BaseAccount định nghĩa bộ khung chuẩn cho mọi tài khoản.
    Đóng gói nghiêm ngặt số dư và các quy tắc nghiệp vụ cốt lõi.
    """
    # Class Attribute
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0):
        # Kiểm tra số tài khoản hợp lệ qua Static Method
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
            
        self._account_number = account_number
        self._account_holder = ""
        # Gán tên qua Setter để tự động chuẩn hóa
        self.account_holder = account_holder
        
        # Private Attribute: Đóng gói nghiêm ngặt số dư tài khoản
        self.__balance = initial_balance

    # Property Getter cho số dư (Không có setter trực tiếp)
    @property
    def balance(self) -> float:
        return self.__balance

    @property
    def account_number(self) -> str:
        return self._account_number

    # Property & Setter cho tên chủ tài khoản (Chuẩn hóa tự động)
    @property
    def account_holder(self) -> str:
        return self._account_holder

    @account_holder.setter
    def account_holder(self, value: str):
        if not value or not value.strip():
            raise ValueError("Tên chủ tài khoản không được trống!")
        # Xóa khoảng trắng thừa và chuyển thành chữ in hoa
        self._account_holder = " ".join(value.strip().split()).upper()

    # Protected Method giúp các lớp con cập nhật số dư an toàn
    def _update_balance(self, amount: float):
        self.__balance += amount

    # Các phương thức trừu tượng (Abstract Methods) bắt buộc ghi đè
    @abc.abstractmethod
    def deposit(self, amount: float):
        pass

    @abc.abstractmethod
    def withdraw(self, amount: float):
        pass

    # Operator Overloading: Nạp chồng toán tử cộng (+)
    def __add__(self, other):
        # Bẫy 3: Kiểm tra kiểu dữ liệu đối ứng
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    # Operator Overloading: Nạp chồng toán tử so sánh nhỏ hơn (<)
    def __lt__(self, other):
        # Bẫy 3: Kiểm tra kiểu dữ liệu đối ứng
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    # 2.6. Static Method: Kiểm tra số tài khoản 10 chữ số
    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return isinstance(account_number, str) and account_number.isdigit() and len(account_number) == 10

    # 2.6. Class Method: Cập nhật tên ngân hàng hệ thống
    @classmethod
    def update_bank_name(cls, new_name: str):
        if not new_name or not new_name.strip():
            raise ValueError("Tên ngân hàng không hợp lệ!")
        cls.bank_name = new_name.strip()


class SavingsAccount(BaseAccount):
    """
    Tài khoản Tiết kiệm: Sinh lãi định kỳ và phạt 2% phí nếu rút trước hạn.
    """
    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0, interest_rate: float = 0.05):
        # Kế thừa thuộc tính lớp cha qua super()
        super().__init__(account_number, account_holder, initial_balance)
        self.interest_rate = interest_rate

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0 VND.")
        self._update_balance(amount)

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0 VND.")
        
        penalty_fee = amount * 0.02
        total_deduct = amount + penalty_fee
        
        if self.balance < total_deduct:
            raise ValueError(f"Không đủ số dư! Cần {total_deduct:,.0f} VND (đã gồm 2% phí phạt: {penalty_fee:,.0f} VND).")
        
        self._update_balance(-total_deduct)
        return penalty_fee

    def apply_interest(self) -> float:
        """Tính lãi dựa trên số dư hiện tại và cộng trực tiếp vào tài khoản."""
        interest_gained = self.balance * self.interest_rate
        self._update_balance(interest_gained)
        return interest_gained


class CreditAccount(BaseAccount):
    """
    Tài khoản Thẻ tín dụng: Tiêu trước trả sau, cho phép số dư âm trong hạn mức thấu chi.
    """
    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0, credit_limit: float = 20000000.0):
        super().__init__(account_number, account_holder, initial_balance)
        self.credit_limit = credit_limit

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0 VND.")
        self._update_balance(amount)

    def withdraw(self, amount: float):
        if_amount_positive = amount > 0
        if not if_amount_positive:
            raise ValueError("Số tiền rút/tiêu phải lớn hơn 0 VND.")
        
        # Bẫy 2: Vượt quá hạn mức tín dụng âm
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép")
            
        self._update_balance(-amount)



class DigitalPremiumMixin:
    """
    Lớp độc lập cung cấp tính năng hoàn tiền cao cấp trực tuyến.
    """
    def cashback_reward(self, amount: float) -> float:
        # Hoàn tiền 1% cho giao dịch trực tuyến lớn hơn 5,000,000 VND
        if amount > 5000000:
            return amount * 0.01
        return 0.0



class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    """
    Tài khoản thế hệ mới tích hợp cả tính năng sinh lãi và hoàn tiền Mixin.
    Đảm bảo cấu trúc kế thừa tuân thủ đúng quy tắc MRO của Python.
    """
    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0, interest_rate: float = 0.05):
        super().__init__(account_number, account_holder, initial_balance, interest_rate)

    def deposit(self, amount: float) -> float:
        # Nạp tiền gốc vào tài khoản qua SavingsAccount
        super().deposit(amount)
        # Kích hoạt hoàn tiền từ Mixin nếu nạp/giao dịch lớn
        cashback_earned = self.cashback_reward(amount)
        if cashback_earned > 0:
            self._update_balance(cashback_earned)
            return cashback_earned
        return 0.0



class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)



def process_payment(payment_gateway, account: BaseAccount, amount: float):
    # Bẫy 4: Sai lệch phương thức trong Duck Typing
    if not hasattr(payment_gateway, "execute_pay") or not callable(getattr(payment_gateway, "execute_pay")):
        raise AttributeError("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")
    payment_gateway.execute_pay(account, amount)



def parse_amount(value_str: str) -> float:
    return float(value_str.replace(",", "").replace(".", "").strip())


def handle_open_account(accounts: list) -> BaseAccount:
    """
    Chức năng 1: Mở tài khoản mới. Trả về tài khoản được mở thành công làm tài khoản hiện tại.
    """
    print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
    print("1. Savings Account (Tài khoản Tiết kiệm)")
    print("2. Credit Account (Tài khoản Tín dụng)")
    print("3. Hybrid Account (Tài khoản Đa năng)")
    type_choice = input("Chọn loại tài khoản (1-3): ").strip()
    
    if type_choice not in ["1", "2", "3"]:
        print("Lựa chọn loại tài khoản không hợp lệ.")
        return None
        
    acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
    if not BaseAccount.validate_account_number(acc_num):
        print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        return None
        
    holder_name = input("Nhập tên chủ tài khoản: ").strip()
    
    try:
        if type_choice == "1":
            rate_str = input("Nhập lãi suất năm (ví dụ 0.05): ").strip()
            interest_rate = float(rate_str) if rate_str else 0.05
            new_acc = SavingsAccount(acc_num, holder_name, initial_balance=10000000.0, interest_rate=interest_rate)
            print("\nMở tài khoản Tiết kiệm thành công!")
        elif type_choice == "2":
            limit_str = input("Nhập hạn mức tín dụng (mặc định 20,000,000 VND): ").strip()
            credit_limit = parse_amount(limit_str) if limit_str else 20000000.0
            new_acc = CreditAccount(acc_num, holder_name, initial_balance=0.0, credit_limit=credit_limit)
            print("\nMở tài khoản Tín dụng thành công!")
        elif type_choice == "3":
            rate_str = input("Nhập lãi suất năm (ví dụ 0.05): ").strip()
            interest_rate = float(rate_str) if rate_str else 0.05
            new_acc = HybridAccount(acc_num, holder_name, initial_balance=10000000.0, interest_rate=interest_rate)
            print("\nMở tài khoản Đa năng Hybrid thành công!")
        
        accounts.append(new_acc)
        print(f"Chủ tài khoản: {new_acc.account_holder}")
        return new_acc
        
    except Exception as e:
        print(f"Lỗi: {e}")
        return None


def handle_view_info(current_account: BaseAccount):
    """
    Chức năng 2: Xem thông tin & Kiểm tra thứ tự kế thừa (MRO).
    """
    if not current_account:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return
        
    print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
    print(f"Loại tài khoản: {current_account.__class__.__name__}")
    print(f"Ngân hàng: {current_account.bank_name}")
    print(f"Số tài khoản: {current_account.account_number}")
    print(f"Chủ tài khoản: {current_account.account_holder}")
    print(f"Số dư: {current_account.balance:,.0f} VND")
    
    if isinstance(current_account, SavingsAccount):
        print(f"Lãi suất: {current_account.interest_rate * 100:.1f}% / năm")
    if isinstance(current_account, CreditAccount):
        print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")
        
    # In danh sách MRO
    print("\nThứ tự kế thừa công khai (MRO):")
    for cls in type(current_account).mro():
        print(f" -> {cls.__name__}")


def handle_transaction(current_account: BaseAccount):
    """
    Chức năng 3: Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình).
    """
    if not current_account:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return
        
    print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
    print("1. Nạp tiền")
    print("2. Rút tiền")
    tx_choice = input("Chọn giao dịch (1-2): ").strip()
    
    try:
        if tx_choice == "1":
            amount_str = input("Nhập số tiền nạp: ").strip()
            amount = parse_amount(amount_str)
            
            if isinstance(current_account, HybridAccount):
                cashback = current_account.deposit(amount)
                print("Nạp tiền thành công!")
                if cashback > 0:
                    print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")
                print(f"Số dư mới: {current_account.balance:,.0f} VND")
            else:
                current_account.deposit(amount)
                print("Nạp tiền thành công!")
                print(f"Số dư hiện tại: {current_account.balance:,.0f} VND")
                
        elif tx_choice == "2":
            amount_str = input("Nhập số tiền cần rút: ").strip()
            amount = parse_amount(amount_str)
            
            if isinstance(current_account, SavingsAccount):
                penalty = current_account.withdraw(amount)
                print("Rút tiền thành công!")
                print(f"Số tiền rút: {amount:,.0f} VND")
                print(f"Phí phạt rút trước hạn (2%): {penalty:,.0f} VND")
                print(f"Số dư còn lại: {current_account.balance:,.0f} VND")
            else:
                current_account.withdraw(amount)
                print("Rút tiền thành công!")
                print(f"Số tiền rút: {amount:,.0f} VND")
                print(f"Số dư hiện tại: {current_account.balance:,.0f} VND")
        else:
            print("Lựa chọn không hợp lệ.")
    except Exception as e:
        print(f"Giao dịch thất bại: {e}")


def handle_apply_interest(current_account: BaseAccount):
    """
    Chức năng 4: Tích lũy / Áp dụng lãi suất định kỳ.
    """
    if not current_account:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return
        
    print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
    if isinstance(current_account, SavingsAccount):
        balance_before = current_account.balance
        interest_gained = current_account.apply_interest()
        print(f"Số dư trước tính lãi: {balance_before:,.0f} VND")
        print(f"Lãi suất năm: {current_account.interest_rate * 100:.1f}%")
        print(f"Tiền lãi nhận được: +{interest_gained:,.0f} VND")
        print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.0f} VND")
    else:
        print("Tính năng không hỗ trợ cho loại tài khoản này.")


def handle_overloading(current_account: BaseAccount, accounts: list):
    """
    Chức năng 5: Kiểm tra tính năng gộp tài khoản & So sánh (Overloading).
    """
    if not current_account:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return
        
    print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
    print(f"Tài khoản hiện tại (A): {current_account.account_holder} (Số dư: {current_account.balance:,.0f} VND)")
    
    other_accs = [acc for acc in accounts if acc.account_number != current_account.account_number]
    if not other_accs:
        print("Hệ thống chưa có tài khoản đối chứng khác. Vui lòng tạo thêm tài khoản tại mục 1.")
        return
        
    for idx, acc in enumerate(other_accs):
        print(f"[{idx}] - STK: {acc.account_number} | Chủ tài khoản: {acc.account_holder} (Số dư: {acc.balance:,.0f} VND)")
        
    other_choice = input("Chọn tài khoản đối ứng (B) từ danh sách hệ thống: ").strip()
    try:
        selected_other = other_accs[int(other_choice)]
        
        # So sánh (__lt__)
        is_less = current_account < selected_other
        print(f"[Kết quả So sánh (__lt__)]: Số dư tài khoản A {'NHỎ HƠN' if is_less else 'LỚN HƠN HOẶC BẰNG'} số dư tài khoản B.")
        
        # Cộng gộp (__add__)
        total_sum = current_account + selected_other
        print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_sum:,.0f} VND.")
    except Exception as e:
        print(f"Lỗi xử lý overloading: {e}")


def handle_duck_typing_payment(current_account: BaseAccount):
    """
    Chức năng 6: Thanh toán hóa đơn qua Cổng trung gian (Duck Typing).
    """
    if not current_account:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return
        
    print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
    print("1. Thanh toán qua VNPay")
    print("2. Thanh toán qua Viettel Money")
    print("3. Kiểm tra cổng lỗi (Bẫy Edge Case 4)")
    gateway_choice = input("Chọn cổng thanh toán (1-3): ").strip()
    
    amount_str = input("Nhập số tiền hóa đơn: ").strip()
    try:
        amount = parse_amount(amount_str)
        
        if gateway_choice == "1":
            gateway = VNPayGateway()
        elif gateway_choice == "2":
            gateway = ViettelMoneyGateway()
        elif gateway_choice == "3":
            # Lớp không có phương thức execute_pay để bẫy lỗi AttributeError
            class DamagedGateway: pass
            gateway = DamagedGateway()
        else:
            print("Cổng thanh toán không hợp lệ.")
            return
        
        try:
            process_payment(gateway, current_account, amount)
            print("Xác thực thanh toán bằng Duck Typing thành công!")
            print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
            print(f"Số dư mới: {current_account.balance:,.0f} VND.")
        except AttributeError as e:
            print(f"[Hệ thống bảo mật]: {e}")
        except Exception as e:
            print(f"Thanh toán thất bại: {e}")
    except Exception as e:
        print(f"Dữ liệu hóa đơn lỗi: {e}")


def main():
    accounts = [
        # 1. Tài khoản Tiết kiệm A (Mẫu đề bài)
        SavingsAccount(account_number="0123456789", account_holder="hoang van duc", initial_balance=10000000.0, interest_rate=0.06),
        # 2. Tài khoản Tiết kiệm B (Đối ứng so sánh)
        SavingsAccount(account_number="0987654321", account_holder="tran thi binh", initial_balance=15000000.0, interest_rate=0.05),
        # 3. Tài khoản Tín dụng C
        CreditAccount(account_number="1111111111", account_holder="nguyen van an", initial_balance=0.0, credit_limit=20000000.0),
        # 4. Tài khoản Hybrid D đa năng cao cấp
        HybridAccount(account_number="2222222222", account_holder="le thi chi", initial_balance=12000000.0, interest_rate=0.07)
    ]
    current_account = accounts[0]

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()
        
        if choice == "1":
            # Gán tài khoản hoạt động mới nhận được từ hàm xử lý mở tài khoản
            new_acc = handle_open_account(accounts)
            if new_acc:
                current_account = new_acc

        elif choice == "2":
            handle_view_info(current_account)

        elif choice == "3":
            handle_transaction(current_account)

        elif choice == "4":
            handle_apply_interest(current_account)

        elif choice == "5":
            handle_overloading(current_account, accounts)

        elif choice == "6":
            handle_duck_typing_payment(current_account)

        elif choice == "7":
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Chức năng đã chọn không hợp lệ, vui lòng chọn lại (1-7)!")


if __name__ == "__main__":
    main()