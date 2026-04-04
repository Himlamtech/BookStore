**Project Overview \- Online Bookstore platform**

1. **Giới thiệu dự án**

Dự án nhằm xây dựng một website bán sách online cho khách hàng cá nhân, cho phép người dùng tìm kiếm sách, xem thông tin chi tiết sách, thêm sách vào giỏ hàng, đặt mua và theo dõi đơn hàng. Hệ thống được định hướng xây dựng theo kiến trúc microservice để hỗ trợ mở rộng các nghiệp vụ như quản lý catalog, đơn hàng, thanh toán, tồn kho và tích hợp các tính năng nâng cao trong tương lai.

2. **Bối cảnh và vấn đề kinh doanh**

Trong kỷ nguyên số 2026, hành vi tiêu dùng đã dịch chuyển mạnh mẽ từ mua sắm trực tiếp sang trực tuyến. Việc duy trì mô hình bán hàng truyền thống (offline) thuần túy không còn là một lựa chọn an toàn mà đã trở thành một rào cản tăng trưởng. Để không bị lỗi thời và duy trì sức cạnh tranh với các đối thủ đã sớm chuyển đổi số, dự án BookStore được đề xuất như một bước đi chiến lược nhằm đưa doanh nghiệp bắt kịp xu hướng thị trường toàn cầu.  
Dưới đây là bảng phân tích giữa những hạn chế của mô hình hiện tại và giải pháp mà website bán hàng online sẽ mang lại:

| Hiện trạng (Pain Points) | Nhu cầu thay đổi (Needs) |
| :---- | :---- |
| **Chi phí vận hành cao:** Phụ thuộc vào việc thuê mặt bằng đắt đỏ và nhân sự trực cửa hàng. | **Tối ưu hóa chi phí:** Chuyển dịch sang mô hình kho bãi tập trung, chỉ cần không gian chứa hàng và đóng gói, giảm tối đa chi phí mặt bằng. |
| **Tiếp cận khách hàng hạn chế:** Chỉ phục vụ được khách quanh khu vực địa lý của cửa hàng. | **Mở rộng quy mô:** Công nghệ hóa việc bán hàng, tập trung quảng bá qua mạng xã hội để tiếp cận khách hàng toàn quốc. |
| **Vận hành thủ công:** Kiểm kho, báo cáo doanh thu và quản lý đầu sách dễ sai sót, thiếu tính chuyên nghiệp. | **Số hóa quản trị:** Nâng cao trải nghiệm vận hành cho Admin thông qua hệ thống quản trị tự động, chính xác và chuyên nghiệp hơn. |
| **Kiến trúc cũ khó mở rộng:** Hệ thống (nếu có) thường ở dạng Monolith, gây khó khăn khi muốn thêm tính năng mới . | **Kiến trúc Microservices:** Xây dựng nền tảng linh hoạt, sẵn sàng tích hợp các công nghệ tiên tiến như **AI** để cá nhân hóa trải nghiệm khách hàng . |

Việc triển khai dự án không chỉ đơn thuần là xây dựng một trang web, mà là tạo ra một hệ sinh thái bán lẻ hiện đại:  
**Đối với khách hàng (Customer Experience)**

- Trải nghiệm mua sắm không giới hạn: Khách hàng có thể tìm kiếm, xem chi tiết và đặt mua sách mọi lúc, mọi nơi với giao diện thân thiện .  
- Tương tác thông minh: Tận dụng sự phát triển của AI (Recommender AI Service) để gợi ý đúng đầu sách khách hàng yêu thích, tạo sự khác biệt so với các shop thông thường.

**Đối với doanh nghiệp (Operational Excellence)**

- Quản trị tập trung: Admin có cái nhìn toàn diện từ khâu nhập kho đến khi đơn hàng giao thành công, giúp việc ra quyết định dựa trên dữ liệu (Data-driven) trở nên dễ dàng.  
- Tăng hiệu suất quảng bá: Tập trung nguồn lực vào Marketing kỹ thuật số và hình ảnh sản phẩm, thay vì lo lắng về việc trang trí mặt bằng vật lý.  
- Sẵn sàng cho tương lai: Với kiến trúc Microservices tách biệt (User, Catalog, Order, v.v.), hệ thống có thể mở rộng quy mô lớn (Scale-up) bất cứ khi nào doanh số tăng vọt mà không gây đình trệ vận hành .

**Dự án này là cực kỳ quan trọng ngay bây giờ vì:**

- Sự sinh tồn: Nếu không chuyển đổi, doanh nghiệp sẽ mất dần thị phần vào tay các nền tảng online có trải nghiệm người dùng tốt hơn.  
- Đón đầu công nghệ: Việc ứng dụng AI và Microservices ngay từ đầu giúp doanh nghiệp sở hữu lợi thế công nghệ vững chắc, giảm chi phí tái cấu trúc sau này .  
- Tối ưu lợi nhuận: Chuyển đổi từ chi phí cố định (mặt bằng) sang chi phí biến đổi linh hoạt (vận hành online) giúp dòng tiền trở nên lành mạnh hơn.

3. **Mục tiêu dự án**  
   1. **Mục tiêu business**  
- Tăng doanh thu bán sách qua kênh online  
- Mở rộng khả năng tiếp cận khách hàng  
- Giảm phụ thuộc vào quy trình bán hàng thủ công  
- Cải thiện tốc độ xử lý đơn hàng  
- Dễ dàng kiểm soát nguồn tiền, số lượng hàng tồn kho

  2. **Mục tiêu hệ thống**  
- Xây dựng website bán sách online với các chức năng mua hàng cơ bản: tìm kiếm sách, xem thông tin chi tiết sách, thêm sách vào giỏ hàng, quản lý giỏ hàng, đặt mua hàng, theo dõi đơn hàng, đánh giá sách  
- Hỗ trợ quản lý sách, danh mục sách, đơn hàng, tồn kho  
- Báo cáo doanh thu chính xác  
- Xây dựng hệ thống theo kiến trúc microservice để dễ mở rộng phát triển thêm các tính năng khác  
- Giao diện rõ ràng, tách biệt theo từng vai trò customer hay admin

4. **Phạm vi dự án**  
   1. **In scope**  
* Chức năng cho khách hàng  
  * Đăng ký/ đăng nhập  
  * Duyệt danh mục sách  
  * Tìm kiếm sách  
  * Xem chi tiết sách  
  * Thêm sách vào giỏ hàng  
  * Quản lý giỏ hàng: thêm/bớt/xóa số lượng sách trong giỏ hàng  
  * Checkout: thực hiện thanh toán sách, để mặc định thanh toán thành công không cần quét mã hay chuyển tiền thật  
  * Theo dõi trạng thái đơn hàng  
  * Xem lịch sử mua hàng  
  * Đánh giá sách đã mua bằng cách vote sao và bình luận

* Chức năng cho admin  
  * Quản lý sách: thêm/sửa/xóa thông tin sách gồm cả số lượng tồn kho  
  * Quản lý danh mục: thêm/sửa/xóa danh mục sách  
  * Tìm kiếm tên sách để thêm/sửa/xóa trong trường hợp nhiều loại sách quá  
  * Quản lý đơn hàng: duyệt đơn hàng của khách hàng, cập nhật trạng thái đang chuẩn bị/ đang giao/ đã giao cho đơn hàng của khách hàng  
      
* Hệ thống  
  * Xây dựng theo kiến trúc microservice  
  * Các service của customer và admin thì dùng hệ quản trị cơ sở dữ liệu MySQL  
  * Các service còn lại dùng hệ quản trị cơ sở dữ liệu Postgresql  
  * Dùng Docker để triển khai

  2. **Out scope**  
* Nhiều nhà bán hàng  
* Sách điện tử ebook  
* Phiếu giảm giá, khuyến mãi  
* Thanh toán thật  
* Gửi mail xác nhận  
* Hủy đơn hàng  
* Nhiều hình thức giao hàng  
* Địa chỉ nhận hàng nằm ngoài phần lãnh thổ đất liền Việt Nam  
* Có bên vận chuyển hay nhà cung cấp  
* Số điện thoại không đúng định dạng  
* Tên người dùng trùng nhau  
* Quên mật khẩu

5. **Đối tượng người dùng**  
* Khách vãng lai (Guest)  
  * Chưa đăng nhập  
  * Xem sách, tìm kiếm, xem chi tiết  
  * Đăng ký tài khoản mới

* Khách hàng đã đăng ký (Customer)  
  * Đăng nhập, đăng ký  
  * Xem sách, tìm kiếm, xem chi tiết  
  * Thêm sách vào giỏ hàng, xem giỏ hàng  
  * Cập nhật giỏ hàng  
  * Đặt hàng, checkout  
  * Cập nhật thông tin nhận hàng như địa chỉ nhận hàng  
  * Theo dõi đơn hàng  
  * Xem lịch sử mua hàng  
  * Đánh giá sách đã mua

* Người quản trị cửa hàng (Admin)  
  * Đăng nhập admin  
  * Quản lý sách  
  * Quản lý danh mục sách  
  * Quản lý tồn kho  
  * Quản lý đơn hàng  
  * Xác nhận đơn hàng, cập nhật trạng thái đơn hàng  
  * Theo dõi báo cáo doanh thu hệ thống

6. **Phạm vi hệ thống và tích hợp**  
* **Lớp giao diện**  
  * Website khách hàng: Giao diện web dành cho khách vãng lai và khách đã đăng ký để duyệt sách, đặt hàng và đánh giá  
  * Hệ thống quản trị: Giao diện dành cho nhân viên vận hành quản lý đầu sách, tồn kho, xử lý đơn hàng và xem báo cáo thống kê


* **Lớp điều phối**  
  * API gateway: đóng vai trò là cửa ngõ duy nhất, chịu trách nhiệm định tuyến yêu cầu, xác thực người dùng qua JWT và kiểm soát lưu lượng


* **Lớp dịch vụ nghiệp vụ**  
  * Nhóm định danh: customer-service, staff-service, auth-service.  
  * Nhóm danh mục và sản phẩm: catalog-service, book-service,  
  * Nhóm bán hàng: cart-service, order-service, ship-service  
  * Nhóm hỗ trợ và thông minh: comment-rate-service, recommender-ai-service  
  * Nhóm thống kê: manager-service


* **Hệ thống bên ngoài và tích hợp**  
  * Thanh toán: không kết nối với bên ngoài vì để mặc định là thanh toán thành công khi “Check out”  
  * Không cần gửi mail thông báo gì  
  * Vận chuyển: không cần đối tác vì chỉ có 1 đơn vị và code cứng, không lựa chọn nhiều


* **Tầng kỹ thuật bổ trợ**  
  * Cơ sở dữ liệu: Nhóm định danh thì dùng hệ quản trị cơ sở dữ liệu MySQL, còn lại thì dùng hệ quản trị cơ sở dữ liệu Postgesql  
  * Hệ thống tìm kiếm: Có thể sử dụng Elasticsearch để hỗ trợ tìm kiếm sách nhanh chóng.  
* **Sơ đồ bối cảnh hệ thống**

7. **Giả định và ràng buộc**  
   1. **Giả định**  
- Doanh nghiệp chỉ bán sách giấy  
- Chỉ có một đơn vị bán  
- Chỉ hỗ trợ thị trường Việt Nam  
- Khi checkout thì mặc định thanh toán thành công, không cần chọn phương thức lằng nhằng  
- Tồn kho quản lý theo đầu sách với số lượng cụ thể

  2. **Ràng buộc**  
- Dùng kiến trúc microservice  
- Framework dùng Django  
- Database thì customer-service, staff-service và auth-service dùng mySQL, còn lại dùng postgresql

---

**User Role List**

| User Role | Goal | Main Interactions | Access Level |
| ----- | ----- | ----- | ----- |
| Guest | Khám phá sản phẩm và quyết định đăng ký | Xem sách, tìm kiếm, xem chi tiết, đăng ký | Public |
| Customer | Mua sách và theo dõi đơn hàng | Giỏ hàng, checkout, theo dõi đơn, đánh giá | Authenticated User |
| Admin | Quản trị vận hành cửa hàng | Quản lý sách, danh mục, đơn hàng, tồn kho, báo cáo | Administrative |

1. **Guest**

Guest là người dùng chưa đăng nhập vào hệ thống. Vai trò này chủ yếu phục vụ nhu cầu khám phá ban đầu, bao gồm xem danh mục sách, tìm kiếm sách và xem thông tin chi tiết của sách. Guest cũng có thể đăng ký tài khoản mới để trở thành Customer. Tuy nhiên, Guest không được phép thêm sản phẩm vào giỏ hàng, đặt mua, theo dõi đơn hàng hay đánh giá sách. 

2. **Customer**

Customer là người dùng đã đăng ký tài khoản và đăng nhập vào hệ thống. Đây là nhóm người dùng chính tạo ra doanh thu cho nền tảng. Customer có thể tìm kiếm sách, xem thông tin chi tiết, thêm sách vào giỏ hàng, cập nhật giỏ hàng, thực hiện checkout, theo dõi trạng thái đơn hàng, xem lịch sử mua hàng và đánh giá những sách đã mua. Customer cũng có thể cập nhật thông tin nhận hàng như địa chỉ giao hàng.

3. **Admin**

Admin là người dùng chịu trách nhiệm vận hành hệ thống bán sách. Admin đăng nhập vào hệ thống quản trị để thực hiện các nghiệp vụ quản lý như thêm, sửa, xóa sách; quản lý danh mục sách; quản lý tồn kho; quản lý đơn hàng; xác nhận đơn hàng; cập nhật trạng thái giao hàng; theo dõi báo cáo doanh thu. Vai trò này giúp doanh nghiệp số hóa quy trình quản trị và giảm sự phụ thuộc vào vận hành thủ công.

---

**BUSINESS PROCESS DOCUMENT**

## **1\. Document Information**

**Document Name:** Business Process Document  
**Project:** Online Bookstore Platform  
**Document Purpose:** Mô tả các quy trình nghiệp vụ chính của hệ thống bán sách online, làm cơ sở cho việc phân tích yêu cầu, thiết kế use case, phân quyền vai trò và phát triển hệ thống.  
**Scope:** Bao gồm các quy trình nghiệp vụ thuộc phạm vi triển khai của hệ thống dành cho **Guest**, **Customer** và **Admin**. Không bao gồm các chức năng đã xác định là out of scope như thanh toán thật, email xác nhận, hủy đơn hàng, nhiều nhà bán hàng, ebook, khuyến mãi hay nhiều phương thức giao hàng.

## **2\. Introduction**

### **2.1. Purpose**

Tài liệu này nhằm mô tả chi tiết các quy trình nghiệp vụ cốt lõi của hệ thống **Online Bookstore Platform**, bao gồm các luồng thao tác chính của khách hàng khi mua sách online và của quản trị viên khi vận hành cửa hàng. Tài liệu giúp các bên liên quan hiểu rõ cách hệ thống vận hành ở góc nhìn nghiệp vụ trước khi đi vào chi tiết kỹ thuật hoặc thiết kế hệ thống.

### **2.2. Business Context**

Dự án được xây dựng nhằm hỗ trợ doanh nghiệp chuyển đổi từ mô hình bán sách truyền thống sang mô hình bán hàng trực tuyến, với các mục tiêu như tăng doanh thu online, mở rộng khả năng tiếp cận khách hàng, giảm phụ thuộc vào quy trình thủ công và nâng cao hiệu quả quản trị vận hành. Hệ thống được định hướng theo kiến trúc microservice để dễ mở rộng trong tương lai.

## **3\. Business Process Overview**

Hệ thống bao gồm ba nhóm người dùng chính:

* **Guest**: người dùng chưa đăng nhập, có thể xem sách, tìm kiếm và đăng ký tài khoản

* **Customer**: người dùng đã đăng ký, có thể mua sách, theo dõi đơn hàng và đánh giá sách

* **Admin**: người quản trị cửa hàng, có quyền quản lý sách, danh mục, tồn kho, đơn hàng và báo cáo doanh thu

Các quy trình nghiệp vụ chính trong hệ thống gồm:

* BP01 – Register Account

* BP02 – Login

* BP03 – Browse and Search Books

* BP04 – View Book Details

* BP05 – Manage Cart

* BP06 – Checkout and Place Order

* BP07 – Track Order and View Purchase History

* BP08 – Review Purchased Book

* BP09 – Manage Books

* BP10 – Manage Categories

* BP11 – Manage Inventory

* BP12 – Process Customer Orders

* BP13 – View Revenue Reports

## **4\. Business Rules and Constraints**

### **4.1. Business Rules**

* Hệ thống chỉ bán **sách giấy**

* Chỉ có **một đơn vị bán hàng**

* Hệ thống chỉ hỗ trợ **thị trường Việt Nam**

* Khi checkout, hệ thống mặc định **thanh toán thành công**

* Chỉ khách hàng đã đăng nhập mới được phép checkout

* Chỉ khách hàng đã mua sách mới được đánh giá sách

* Tồn kho được quản lý theo từng đầu sách và số lượng cụ thể

* Admin là vai trò duy nhất được phép quản lý dữ liệu vận hành như sách, danh mục, đơn hàng và tồn kho

### **4.2. Constraints**

* Hệ thống sử dụng **kiến trúc microservice**

* Framework sử dụng là **Django**

* `customer-service`, `staff-service`, `auth-service` dùng **MySQL**

* Các service còn lại dùng **PostgreSQL**

* Hệ thống được triển khai bằng **Docker**

### **4.3. Out of Scope**

Các nội dung sau không thuộc phạm vi tài liệu này:

* Nhiều nhà bán hàng

* Ebook

* Phiếu giảm giá / khuyến mãi

* Thanh toán thật

* Gửi mail xác nhận

* Hủy đơn hàng

* Nhiều hình thức giao hàng

* Giao hàng ngoài lãnh thổ đất liền Việt Nam

* Tích hợp đối tác vận chuyển

* Chức năng quên mật khẩu

# **5\. Detailed Business Processes**

## **BP01 – Register Account**

### **1\. Process Name:** Register Account

### **2\. Objective:** Cho phép người dùng chưa có tài khoản đăng ký tài khoản mới để trở thành Customer của hệ thống.

### **3\. Actors**

* Guest

* System

### **4\. Trigger** Guest muốn tạo tài khoản mới để sử dụng các chức năng mua hàng.

### **5\. Preconditions**

* Guest chưa đăng nhập vào hệ thống.

* Hệ thống đang hoạt động bình thường.

### **6\. Main Flow**

1. Guest truy cập website bán sách online.

2. Guest chọn chức năng đăng ký tài khoản.

3. Hệ thống hiển thị biểu mẫu đăng ký.

4. Guest nhập các thông tin cần thiết để tạo tài khoản.

5. Guest xác nhận gửi thông tin đăng ký.

6. Hệ thống kiểm tra tính hợp lệ của dữ liệu.

7. Hệ thống tạo tài khoản mới cho người dùng.

8. Hệ thống thông báo đăng ký thành công.

### **7\. Alternative Flows**

**AF1. Guest muốn chuyển sang đăng nhập**

* Guest hủy thao tác đăng ký.

* Hệ thống chuyển sang màn hình đăng nhập.

### **8\. Exception Flows**

**EF1. Dữ liệu đăng ký không hợp lệ**

* Hệ thống thông báo lỗi.

* Guest nhập lại thông tin.

### **9\. Postconditions**

* Một tài khoản Customer mới được tạo thành công trong hệ thống.

### **10\. Related Modules/Services**

* auth-service

* customer-service

Phần này dựa trên phạm vi có chức năng đăng ký/đăng nhập cho khách hàng và đối tượng người dùng Guest.

## 

## **BP02 – Login**

### **1\. Process Name** Login

### **2\. Objective** Cho phép Customer hoặc Admin đăng nhập vào hệ thống để truy cập các chức năng theo quyền của mình.

### **3\. Actors**

* Customer

* Admin

* System

### **4\. Trigger** Người dùng muốn truy cập các chức năng yêu cầu xác thực.

### **5\. Preconditions**

* Người dùng đã có tài khoản hợp lệ.

* Hệ thống xác thực đang hoạt động.

### **6\. Main Flow**

1. Người dùng chọn chức năng đăng nhập.

2. Hệ thống hiển thị màn hình đăng nhập.

3. Người dùng nhập thông tin đăng nhập.

4. Hệ thống kiểm tra thông tin xác thực.

5. Nếu hợp lệ, hệ thống tạo phiên đăng nhập và cấp quyền theo vai trò.

6. Hệ thống chuyển người dùng đến giao diện tương ứng.

### **7\. Alternative Flows**

**AF1. Admin đăng nhập từ giao diện quản trị**

* Hệ thống nhận diện vai trò admin.

* Hệ thống chuyển tới dashboard quản trị.

### **8\. Exception Flows**

**EF1. Thông tin đăng nhập không đúng**

* Hệ thống thông báo đăng nhập thất bại.

* Người dùng nhập lại thông tin.

### **9\. Postconditions**

* Người dùng được đăng nhập thành công và truy cập đúng khu vực chức năng.

### **10\. Related Modules/Services**

* auth-service

* customer-service

* staff-service

* API gateway

## 

## **BP03 – Browse and Search Books**

### **1\. Process Name** Browse and Search Books

### **2\. Objective** Cho phép Guest hoặc Customer duyệt danh mục sách và tìm kiếm sách theo nhu cầu.

### **3\. Actors**

* Guest

* Customer

* System

### **4\. Trigger** Người dùng muốn khám phá hoặc tìm một đầu sách trên website.

### **5\. Preconditions**

* Hệ thống đã có dữ liệu sách và danh mục.

* Website hoạt động bình thường.

### **6\. Main Flow**

1. Người dùng truy cập website.

2. Người dùng chọn duyệt danh mục sách hoặc nhập từ khóa tìm kiếm.

3. Hệ thống tiếp nhận yêu cầu.

4. Hệ thống truy xuất dữ liệu sách phù hợp.

5. Hệ thống hiển thị danh sách sách theo danh mục hoặc kết quả tìm kiếm.

6. Người dùng xem các kết quả hiển thị.

### **7\. Alternative Flows**

**AF1. Người dùng duyệt theo danh mục**

* Hệ thống hiển thị sách thuộc danh mục đã chọn.

**AF2. Người dùng tìm kiếm theo tên sách**

* Hệ thống hiển thị các kết quả khớp với từ khóa tìm kiếm.

### **8\. Exception Flows**

**EF1. Không có kết quả phù hợp**

* Hệ thống thông báo không tìm thấy sách phù hợp.

### **9\. Postconditions**

* Người dùng nhận được danh sách sách để tiếp tục xem chi tiết hoặc mua hàng.

### **10\. Related Modules/Services**

* catalog-service

* book-service

* recommender-ai-service (mở rộng trong tương lai)

* Elasticsearch (nếu áp dụng)

## **BP04 – View Book Details**

### **1\. Process Name** View Book Details

### **2\. Objective** Cho phép Guest hoặc Customer xem thông tin chi tiết của một quyển sách trước khi quyết định mua.

### **3\. Actors**

* Guest

* Customer

* System

### **4\. Trigger** Người dùng chọn một quyển sách từ danh sách hiển thị.

### **5\. Preconditions**

* Quyển sách tồn tại trong hệ thống.

### **6\. Main Flow**

1. Người dùng chọn một sách từ danh sách.

2. Hệ thống truy xuất thông tin chi tiết của sách.

3. Hệ thống hiển thị các thông tin liên quan như tên sách, mô tả, danh mục, giá bán và tồn kho.

4. Người dùng đọc thông tin và quyết định thao tác tiếp theo.

### **7\. Alternative Flows**

**AF1. Người dùng quay lại danh sách sách**

* Hệ thống đưa người dùng trở lại màn hình trước đó.

### **8\. Exception Flows**

**EF1. Sách không tồn tại hoặc không còn khả dụng**

* Hệ thống thông báo không thể hiển thị chi tiết sách.

### **9\. Postconditions**

* Người dùng có đủ thông tin để quyết định thêm sách vào giỏ hàng hoặc tiếp tục tìm kiếm.

### **10\. Related Modules/Services**

* book-service

* catalog-service

* comment-rate-service

## **BP05 – Manage Cart**

### **1\. Process Name** Manage Cart

### **2\. Objective** Cho phép Customer thêm sách vào giỏ hàng và điều chỉnh nội dung giỏ hàng trước khi đặt mua.

### **3\. Actors**

* Customer

* System

### **4\. Trigger** Customer muốn lưu lại sách dự định mua.

### **5\. Preconditions**

* Customer đã đăng nhập.

* Sách được chọn tồn tại trong hệ thống.

### **6\. Main Flow**

1. Customer xem chi tiết một quyển sách.

2. Customer chọn số lượng muốn mua.

3. Customer chọn thêm sách vào giỏ hàng.

4. Hệ thống kiểm tra tính hợp lệ của số lượng.

5. Hệ thống thêm sách vào giỏ hàng của Customer.

6. Customer truy cập giỏ hàng.

7. Hệ thống hiển thị danh sách sách trong giỏ.

8. Customer tăng, giảm hoặc xóa số lượng sách trong giỏ.

9. Hệ thống cập nhật giỏ hàng tương ứng.

### **7\. Alternative Flows**

**AF1. Customer thêm nhiều loại sách vào giỏ**

* Hệ thống cập nhật giỏ hàng theo từng lần thêm mới.

### **8\. Exception Flows**

**EF1. Số lượng yêu cầu vượt quá tồn kho**

* Hệ thống từ chối cập nhật và thông báo số lượng không hợp lệ.

**EF2. Giỏ hàng không có sản phẩm**

* Hệ thống hiển thị trạng thái giỏ hàng trống.

### **9\. Postconditions**

* Giỏ hàng của Customer được cập nhật đúng với lựa chọn mới nhất.

### **10\. Related Modules/Services**

* cart-service

* book-service

* auth-service

## **BP06 – Checkout and Place Order**

### **1\. Process Name** Checkout and Place Order

### **2\. Objective** Cho phép Customer xác nhận giỏ hàng, nhập thông tin nhận hàng và tạo đơn hàng thành công.

### **3\. Actors**

* Customer

* System

### **4\. Trigger**Customer muốn hoàn tất việc mua các sách đã chọn trong giỏ hàng.

### **5\. Preconditions**

* Customer đã đăng nhập.

* Giỏ hàng không trống.

* Sách trong giỏ hàng còn tồn kho.

* Customer có thông tin nhận hàng hợp lệ.

### **6\. Main Flow**

1. Customer truy cập giỏ hàng.

2. Customer kiểm tra lại danh sách sách và số lượng.

3. Customer chọn chức năng checkout.

4. Hệ thống hiển thị màn hình xác nhận đơn hàng.

5. Customer nhập hoặc cập nhật địa chỉ nhận hàng.

6. Customer xác nhận đặt hàng.

7. Hệ thống kiểm tra dữ liệu đơn hàng.

8. Hệ thống tạo đơn hàng mới.

9. Hệ thống mặc định đánh dấu thanh toán thành công.

10. Hệ thống cập nhật tồn kho tương ứng.

11. Hệ thống khởi tạo trạng thái đơn hàng ban đầu.

12. Hệ thống thông báo đặt hàng thành công.

13. Customer có thể xem đơn hàng trong lịch sử mua hàng hoặc theo dõi đơn hàng.

### **7\. Alternative Flows**

**AF1. Customer cập nhật lại thông tin nhận hàng trước khi xác nhận**

* Hệ thống lưu thông tin mới rồi tiếp tục quy trình checkout.

### **8\. Exception Flows**

**EF1. Giỏ hàng trống**

* Hệ thống không cho phép checkout.

**EF2. Sách không đủ tồn kho**

* Hệ thống yêu cầu Customer điều chỉnh giỏ hàng.

**EF3. Thông tin nhận hàng không hợp lệ**

* Hệ thống thông báo lỗi và yêu cầu nhập lại.

### **9\. Postconditions**

* Một đơn hàng mới được tạo thành công.

* Tồn kho được cập nhật.

* Customer có thể theo dõi trạng thái đơn hàng.

### **10\. Business Rules**

* Thanh toán mặc định thành công.

* Không yêu cầu kết nối cổng thanh toán bên ngoài.

* Không hỗ trợ nhiều hình thức giao hàng.

* Chỉ hỗ trợ địa chỉ giao hàng thuộc lãnh thổ đất liền Việt Nam.

### **11\. Related Modules/Services**

* cart-service

* order-service

* ship-service

* book-service

* auth-service

## **BP07 – Track Order and View Purchase History**

### **1\. Process Name** Track Order and View Purchase History

### **2\. Objective** Cho phép Customer xem trạng thái đơn hàng hiện tại và lịch sử mua hàng trước đó.

### **3\. Actors**

* Customer

* System

### **4\. Trigger** Customer muốn kiểm tra tình trạng đơn hàng hoặc xem lại các đơn đã mua.

### **5\. Preconditions**

* Customer đã đăng nhập.

* Customer đã có ít nhất một đơn hàng trong hệ thống.

### **6\. Main Flow**

1. Customer đăng nhập vào hệ thống.

2. Customer chọn chức năng theo dõi đơn hàng hoặc lịch sử mua hàng.

3. Hệ thống truy xuất dữ liệu đơn hàng của Customer.

4. Hệ thống hiển thị danh sách đơn hàng cùng trạng thái tương ứng.

5. Customer chọn một đơn hàng để xem chi tiết.

6. Hệ thống hiển thị thông tin chi tiết đơn hàng và trạng thái hiện tại.

### **7\. Alternative Flows**

**AF1. Customer chỉ xem danh sách đơn hàng**

* Hệ thống giữ ở mức hiển thị danh sách tổng quan.

### **8\. Exception Flows**

**EF1. Customer chưa có đơn hàng nào**

* Hệ thống hiển thị thông báo chưa có lịch sử mua hàng.

### **9\. Postconditions**

* Customer nắm được thông tin lịch sử mua hàng và tình trạng xử lý đơn hàng.

### **10\. Related Modules/Services**

* order-service

* auth-service

## **BP08 – Review Purchased Book**

### **1\. Process Name** Review Purchased Book

### **2\. Objective** Cho phép Customer đánh giá các sách đã mua bằng số sao và bình luận.

### **3\. Actors**

* Customer

* System

### **4\. Trigger** Customer muốn đưa ra nhận xét về một quyển sách đã mua.

### **5\. Preconditions**

* Customer đã đăng nhập.

* Customer đã mua sách.

* Đơn hàng liên quan đã được ghi nhận trong hệ thống.

### **6\. Main Flow**

1. Customer truy cập danh sách đơn hàng hoặc lịch sử mua hàng.

2. Customer chọn sách đã mua muốn đánh giá.

3. Hệ thống hiển thị giao diện đánh giá.

4. Customer nhập số sao và bình luận.

5. Customer xác nhận gửi đánh giá.

6. Hệ thống kiểm tra điều kiện đánh giá.

7. Hệ thống lưu nội dung đánh giá.

8. Hệ thống hiển thị đánh giá trên trang sách.

### **7\. Alternative Flows**

**AF1. Customer chỉ chấm sao mà không bình luận dài**

* Hệ thống vẫn ghi nhận đánh giá hợp lệ.

### **8\. Exception Flows**

**EF1. Customer chưa mua sách đó**

* Hệ thống từ chối tạo đánh giá.

**EF2. Nội dung đánh giá không hợp lệ**

* Hệ thống yêu cầu cập nhật lại nội dung.

### **9\. Postconditions**

* Đánh giá mới của Customer được lưu thành công và liên kết với sách tương ứng.

### **10\. Business Rules**

* Chỉ sách đã mua mới được đánh giá.

### **11\. Related Modules/Services**

* comment-rate-service

* order-service

* auth-service

* book-service

## **BP09 – Manage Books**

### **1\. Process Name**

Manage Books

### **2\. Objective**

Cho phép Admin thêm mới, chỉnh sửa, xóa và tìm kiếm sách trong hệ thống quản trị.

### **3\. Actors**

* Admin

* System

### **4\. Trigger**

Admin cần cập nhật danh sách sách đang kinh doanh.

### **5\. Preconditions**

* Admin đã đăng nhập thành công.

* Hệ thống quản trị đang hoạt động bình thường.

### **6\. Main Flow**

1. Admin đăng nhập vào hệ thống quản trị.

2. Admin truy cập chức năng quản lý sách.

3. Hệ thống hiển thị danh sách sách hiện có.

4. Admin chọn thao tác thêm mới, chỉnh sửa, xóa hoặc tìm kiếm sách.

5. Nếu thêm mới, Admin nhập thông tin sách.

6. Hệ thống kiểm tra tính hợp lệ của dữ liệu.

7. Hệ thống lưu thay đổi.

8. Hệ thống cập nhật danh sách sách.

### **7\. Alternative Flows**

**AF1. Admin tìm kiếm sách theo tên**

* Hệ thống hiển thị các sách phù hợp với từ khóa tìm kiếm.

**AF2. Admin chỉnh sửa sách**

* Hệ thống lưu lại thông tin mới của sách.

**AF3. Admin xóa sách**

* Hệ thống loại bỏ sách khỏi danh mục hiển thị.

### **8\. Exception Flows**

**EF1. Dữ liệu sách không hợp lệ**

* Hệ thống thông báo lỗi và yêu cầu nhập lại.

**EF2. Không tìm thấy sách cần thao tác**

* Hệ thống hiển thị thông báo phù hợp.

### **9\. Postconditions**

* Danh sách sách trên hệ thống phản ánh chính xác thay đổi từ phía Admin.

### **10\. Related Modules/Services**

* book-service

* catalog-service

* manager-service

## **BP10 – Manage Categories**

### **1\. Process Name**

Manage Categories

### **2\. Objective**

Cho phép Admin thêm, sửa, xóa danh mục sách trong hệ thống.

### **3\. Actors**

* Admin

* System

### **4\. Trigger**

Admin muốn tổ chức lại cấu trúc phân loại sách.

### **5\. Preconditions**

* Admin đã đăng nhập vào hệ thống quản trị.

### **6\. Main Flow**

1. Admin truy cập chức năng quản lý danh mục.

2. Hệ thống hiển thị danh sách danh mục hiện có.

3. Admin chọn thêm mới, sửa hoặc xóa danh mục.

4. Admin nhập hoặc cập nhật thông tin danh mục.

5. Hệ thống kiểm tra dữ liệu.

6. Hệ thống lưu thay đổi.

7. Hệ thống hiển thị danh mục sau cập nhật.

### **7\. Alternative Flows**

**AF1. Admin chỉ chỉnh sửa tên danh mục**

* Hệ thống cập nhật trực tiếp thông tin danh mục.

### **8\. Exception Flows**

**EF1. Dữ liệu danh mục không hợp lệ**

* Hệ thống yêu cầu Admin nhập lại.

### **9\. Postconditions**

* Dữ liệu danh mục được cập nhật đúng với thao tác quản trị.

### **10\. Related Modules/Services**

* catalog-service

* manager-service

## **BP11 – Manage Inventory**

### **1\. Process Name**

Manage Inventory

### **2\. Objective**

Cho phép Admin kiểm soát và cập nhật số lượng tồn kho của từng đầu sách.

### **3\. Actors**

* Admin

* System

### **4\. Trigger**

Admin cần cập nhật số lượng tồn kho sau khi nhập dữ liệu sách hoặc theo dõi hoạt động bán hàng.

### **5\. Preconditions**

* Admin đã đăng nhập.

* Sách đã tồn tại trong hệ thống.

### **6\. Main Flow**

1. Admin truy cập chức năng quản lý tồn kho.

2. Hệ thống hiển thị danh sách sách cùng số lượng tồn hiện tại.

3. Admin chọn đầu sách cần cập nhật.

4. Admin nhập số lượng tồn kho mới hoặc điều chỉnh số lượng.

5. Hệ thống kiểm tra tính hợp lệ của dữ liệu.

6. Hệ thống cập nhật tồn kho.

7. Hệ thống hiển thị tồn kho mới.

### **7\. Alternative Flows**

**AF1. Tồn kho được cập nhật gián tiếp sau khi có đơn hàng**

* Hệ thống tự động điều chỉnh tồn kho sau khi checkout thành công.

### **8\. Exception Flows**

**EF1. Số lượng tồn kho không hợp lệ**

* Hệ thống từ chối cập nhật và yêu cầu nhập lại.

### **9\. Postconditions**

* Số lượng tồn kho của từng đầu sách được cập nhật chính xác.

### **10\. Business Rules**

* Tồn kho được quản lý theo đầu sách với số lượng cụ thể.

### **11\. Related Modules/Services**

* book-service

* manager-service

* order-service

## **BP12 – Process Customer Orders**

### **1\. Process Name**

Process Customer Orders

### **2\. Objective**

Cho phép Admin tiếp nhận, xác nhận và cập nhật trạng thái xử lý đơn hàng của Customer.

### **3\. Actors**

* Admin

* Customer

* System

### **4\. Trigger**

Một đơn hàng mới được tạo thành công sau khi Customer checkout.

### **5\. Preconditions**

* Đơn hàng tồn tại trong hệ thống.

* Admin đã đăng nhập.

### **6\. Main Flow**

1. Customer hoàn tất đặt hàng.

2. Hệ thống ghi nhận đơn hàng mới.

3. Admin truy cập chức năng quản lý đơn hàng.

4. Hệ thống hiển thị danh sách đơn hàng.

5. Admin chọn một đơn hàng để xem chi tiết.

6. Admin xác nhận đơn hàng.

7. Hệ thống cập nhật trạng thái sang “đang chuẩn bị”.

8. Khi đơn hàng được bàn giao xử lý, Admin cập nhật trạng thái sang “đang giao”.

9. Khi đơn hàng hoàn tất, Admin cập nhật trạng thái sang “đã giao”.

10. Customer xem trạng thái đơn hàng từ giao diện người dùng.

### **7\. Alternative Flows**

**AF1. Admin chỉ xem đơn hàng mà chưa cập nhật trạng thái**

* Hệ thống giữ nguyên trạng thái hiện tại.

### **8\. Exception Flows**

**EF1. Không tìm thấy đơn hàng**

* Hệ thống hiển thị thông báo lỗi.

**EF2. Cập nhật trạng thái không hợp lệ**

* Hệ thống từ chối thao tác cập nhật.

### **9\. Postconditions**

* Trạng thái đơn hàng được cập nhật chính xác theo tiến trình xử lý.

### **10\. Business Rules**

* Chỉ Admin được quyền cập nhật trạng thái đơn hàng.

* Trạng thái đơn hàng được cập nhật tuần tự theo nghiệp vụ.

### **11\. Related Modules/Services**

* order-service

* ship-service

* manager-service

* auth-service

## **BP13 – View Revenue Reports**

### **1\. Process Name**

View Revenue Reports

### **2\. Objective**

Cho phép Admin theo dõi báo cáo doanh thu của hệ thống để hỗ trợ quản trị và ra quyết định.

### **3\. Actors**

* Admin

* System

### **4\. Trigger**

Admin cần xem số liệu tổng hợp về doanh thu bán sách.

### **5\. Preconditions**

* Admin đã đăng nhập.

* Hệ thống đã có dữ liệu đơn hàng.

### **6\. Main Flow**

1. Admin truy cập chức năng báo cáo doanh thu.

2. Hệ thống truy xuất dữ liệu liên quan đến đơn hàng và doanh thu.

3. Hệ thống tổng hợp dữ liệu.

4. Hệ thống hiển thị báo cáo doanh thu cho Admin.

5. Admin sử dụng dữ liệu để theo dõi tình hình vận hành.

### **7\. Alternative Flows**

**AF1. Admin chỉ xem báo cáo tổng quan**

* Hệ thống hiển thị các chỉ số tổng hợp.

### **8\. Exception Flows**

**EF1. Chưa có dữ liệu doanh thu**

* Hệ thống hiển thị trạng thái chưa có dữ liệu.

### **9\. Postconditions**

* Admin nắm được tình hình doanh thu hiện tại của hệ thống.

### **10\. Related Modules/Services**

* manager-service

* order-service

# **6\. Process Relationship Summary**

Các quy trình trong hệ thống có mối liên hệ logic với nhau như sau:

* **BP01 Register Account** và **BP02 Login** là điều kiện đầu vào cho các nghiệp vụ của Customer và Admin

* **BP03 Browse and Search Books** dẫn tới **BP04 View Book Details**

* **BP04 View Book Details** thường dẫn tới **BP05 Manage Cart**

* **BP05 Manage Cart** là tiền đề của **BP06 Checkout and Place Order**

* Sau khi đặt hàng, Customer sử dụng **BP07 Track Order and View Purchase History**

* Từ lịch sử mua hàng, Customer có thể thực hiện **BP08 Review Purchased Book**

* Về phía quản trị, **BP09 Manage Books**, **BP10 Manage Categories**, **BP11 Manage Inventory** và **BP12 Process Customer Orders** là các nghiệp vụ vận hành lõi

* **BP13 View Revenue Reports** sử dụng dữ liệu sinh ra từ quá trình bán hàng và xử lý đơn hàng

---

**BUSINESS PROCESS DOCUMENT**

## **1\. Document Information**

**Document Name:** Business Process Document  
**Project:** Online Bookstore Platform  
**Document Purpose:** Mô tả các quy trình nghiệp vụ chính của hệ thống bán sách online, làm cơ sở cho việc phân tích yêu cầu, thiết kế use case, phân quyền vai trò và phát triển hệ thống.  
**Scope:** Bao gồm các quy trình nghiệp vụ thuộc phạm vi triển khai của hệ thống dành cho **Guest**, **Customer** và **Admin**. Không bao gồm các chức năng đã xác định là out of scope như thanh toán thật, email xác nhận, hủy đơn hàng, nhiều nhà bán hàng, ebook, khuyến mãi hay nhiều phương thức giao hàng.

## **2\. Introduction**

### **2.1. Purpose**

Tài liệu này nhằm mô tả chi tiết các quy trình nghiệp vụ cốt lõi của hệ thống **Online Bookstore Platform**, bao gồm các luồng thao tác chính của khách hàng khi mua sách online và của quản trị viên khi vận hành cửa hàng. Tài liệu giúp các bên liên quan hiểu rõ cách hệ thống vận hành ở góc nhìn nghiệp vụ trước khi đi vào chi tiết kỹ thuật hoặc thiết kế hệ thống.

### **2.2. Business Context**

Dự án được xây dựng nhằm hỗ trợ doanh nghiệp chuyển đổi từ mô hình bán sách truyền thống sang mô hình bán hàng trực tuyến, với các mục tiêu như tăng doanh thu online, mở rộng khả năng tiếp cận khách hàng, giảm phụ thuộc vào quy trình thủ công và nâng cao hiệu quả quản trị vận hành. Hệ thống được định hướng theo kiến trúc microservice để dễ mở rộng trong tương lai.

## **3\. Business Process Overview**

Hệ thống bao gồm ba nhóm người dùng chính:

* **Guest**: người dùng chưa đăng nhập, có thể xem sách, tìm kiếm và đăng ký tài khoản

* **Customer**: người dùng đã đăng ký, có thể mua sách, theo dõi đơn hàng và đánh giá sách

* **Admin**: người quản trị cửa hàng, có quyền quản lý sách, danh mục, tồn kho, đơn hàng và báo cáo doanh thu

Các quy trình nghiệp vụ chính trong hệ thống gồm:

* BP01 – Register Account

* BP02 – Login

* BP03 – Browse and Search Books

* BP04 – View Book Details

* BP05 – Manage Cart

* BP06 – Checkout and Place Order

* BP07 – Track Order and View Purchase History

* BP08 – Review Purchased Book

* BP09 – Manage Books

* BP10 – Manage Categories

* BP11 – Manage Inventory

* BP12 – Process Customer Orders

* BP13 – View Revenue Reports

## **4\. Business Rules and Constraints**

### **4.1. Business Rules**

* Hệ thống chỉ bán **sách giấy**

* Chỉ có **một đơn vị bán hàng**

* Hệ thống chỉ hỗ trợ **thị trường Việt Nam**

* Khi checkout, hệ thống mặc định **thanh toán thành công**

* Chỉ khách hàng đã đăng nhập mới được phép checkout

* Chỉ khách hàng đã mua sách mới được đánh giá sách

* Tồn kho được quản lý theo từng đầu sách và số lượng cụ thể

* Admin là vai trò duy nhất được phép quản lý dữ liệu vận hành như sách, danh mục, đơn hàng và tồn kho

### **4.2. Constraints**

* Hệ thống sử dụng **kiến trúc microservice**

* Framework sử dụng là **Django**

* `customer-service`, `staff-service`, `auth-service` dùng **MySQL**

* Các service còn lại dùng **PostgreSQL**

* Hệ thống được triển khai bằng **Docker**

### **4.3. Out of Scope**

Các nội dung sau không thuộc phạm vi tài liệu này:

* Nhiều nhà bán hàng

* Ebook

* Phiếu giảm giá / khuyến mãi

* Thanh toán thật

* Gửi mail xác nhận

* Hủy đơn hàng

* Nhiều hình thức giao hàng

* Giao hàng ngoài lãnh thổ đất liền Việt Nam

* Tích hợp đối tác vận chuyển

* Chức năng quên mật khẩu

# **5\. Detailed Business Processes**

## **BP01 – Register Account**

### **1\. Process Name:** Register Account

### **2\. Objective:** Cho phép người dùng chưa có tài khoản đăng ký tài khoản mới để trở thành Customer của hệ thống.

### **3\. Actors**

* Guest

* System

### **4\. Trigger** Guest muốn tạo tài khoản mới để sử dụng các chức năng mua hàng.

### **5\. Preconditions**

* Guest chưa đăng nhập vào hệ thống.

* Hệ thống đang hoạt động bình thường.

### **6\. Main Flow**

1. Guest truy cập website bán sách online.

2. Guest chọn chức năng đăng ký tài khoản.

3. Hệ thống hiển thị biểu mẫu đăng ký.

4. Guest nhập các thông tin cần thiết để tạo tài khoản.

5. Guest xác nhận gửi thông tin đăng ký.

6. Hệ thống kiểm tra tính hợp lệ của dữ liệu.

7. Hệ thống tạo tài khoản mới cho người dùng.

8. Hệ thống thông báo đăng ký thành công.

### **7\. Alternative Flows**

**AF1. Guest muốn chuyển sang đăng nhập**

* Guest hủy thao tác đăng ký.

* Hệ thống chuyển sang màn hình đăng nhập.

### **8\. Exception Flows**

**EF1. Dữ liệu đăng ký không hợp lệ**

* Hệ thống thông báo lỗi.

* Guest nhập lại thông tin.

### **9\. Postconditions**

* Một tài khoản Customer mới được tạo thành công trong hệ thống.

### **10\. Related Modules/Services**

* auth-service

* customer-service

Phần này dựa trên phạm vi có chức năng đăng ký/đăng nhập cho khách hàng và đối tượng người dùng Guest.

## 

## **BP02 – Login**

### **1\. Process Name** Login

### **2\. Objective** Cho phép Customer hoặc Admin đăng nhập vào hệ thống để truy cập các chức năng theo quyền của mình.

### **3\. Actors**

* Customer

* Admin

* System

### **4\. Trigger** Người dùng muốn truy cập các chức năng yêu cầu xác thực.

### **5\. Preconditions**

* Người dùng đã có tài khoản hợp lệ.

* Hệ thống xác thực đang hoạt động.

### **6\. Main Flow**

1. Người dùng chọn chức năng đăng nhập.

2. Hệ thống hiển thị màn hình đăng nhập.

3. Người dùng nhập thông tin đăng nhập.

4. Hệ thống kiểm tra thông tin xác thực.

5. Nếu hợp lệ, hệ thống tạo phiên đăng nhập và cấp quyền theo vai trò.

6. Hệ thống chuyển người dùng đến giao diện tương ứng.

### **7\. Alternative Flows**

**AF1. Admin đăng nhập từ giao diện quản trị**

* Hệ thống nhận diện vai trò admin.

* Hệ thống chuyển tới dashboard quản trị.

### **8\. Exception Flows**

**EF1. Thông tin đăng nhập không đúng**

* Hệ thống thông báo đăng nhập thất bại.

* Người dùng nhập lại thông tin.

### **9\. Postconditions**

* Người dùng được đăng nhập thành công và truy cập đúng khu vực chức năng.

### **10\. Related Modules/Services**

* auth-service

* customer-service

* staff-service

* API gateway

## 

## **BP03 – Browse and Search Books**

### **1\. Process Name** Browse and Search Books

### **2\. Objective** Cho phép Guest hoặc Customer duyệt danh mục sách và tìm kiếm sách theo nhu cầu.

### **3\. Actors**

* Guest

* Customer

* System

### **4\. Trigger** Người dùng muốn khám phá hoặc tìm một đầu sách trên website.

### **5\. Preconditions**

* Hệ thống đã có dữ liệu sách và danh mục.

* Website hoạt động bình thường.

### **6\. Main Flow**

1. Người dùng truy cập website.

2. Người dùng chọn duyệt danh mục sách hoặc nhập từ khóa tìm kiếm.

3. Hệ thống tiếp nhận yêu cầu.

4. Hệ thống truy xuất dữ liệu sách phù hợp.

5. Hệ thống hiển thị danh sách sách theo danh mục hoặc kết quả tìm kiếm.

6. Người dùng xem các kết quả hiển thị.

### **7\. Alternative Flows**

**AF1. Người dùng duyệt theo danh mục**

* Hệ thống hiển thị sách thuộc danh mục đã chọn.

**AF2. Người dùng tìm kiếm theo tên sách**

* Hệ thống hiển thị các kết quả khớp với từ khóa tìm kiếm.

### **8\. Exception Flows**

**EF1. Không có kết quả phù hợp**

* Hệ thống thông báo không tìm thấy sách phù hợp.

### **9\. Postconditions**

* Người dùng nhận được danh sách sách để tiếp tục xem chi tiết hoặc mua hàng.

### **10\. Related Modules/Services**

* catalog-service

* book-service

* recommender-ai-service (mở rộng trong tương lai)

* Elasticsearch (nếu áp dụng)

## **BP04 – View Book Details**

### **1\. Process Name** View Book Details

### **2\. Objective** Cho phép Guest hoặc Customer xem thông tin chi tiết của một quyển sách trước khi quyết định mua.

### **3\. Actors**

* Guest

* Customer

* System

### **4\. Trigger** Người dùng chọn một quyển sách từ danh sách hiển thị.

### **5\. Preconditions**

* Quyển sách tồn tại trong hệ thống.

### **6\. Main Flow**

1. Người dùng chọn một sách từ danh sách.

2. Hệ thống truy xuất thông tin chi tiết của sách.

3. Hệ thống hiển thị các thông tin liên quan như tên sách, mô tả, danh mục, giá bán và tồn kho.

4. Người dùng đọc thông tin và quyết định thao tác tiếp theo.

### **7\. Alternative Flows**

**AF1. Người dùng quay lại danh sách sách**

* Hệ thống đưa người dùng trở lại màn hình trước đó.

### **8\. Exception Flows**

**EF1. Sách không tồn tại hoặc không còn khả dụng**

* Hệ thống thông báo không thể hiển thị chi tiết sách.

### **9\. Postconditions**

* Người dùng có đủ thông tin để quyết định thêm sách vào giỏ hàng hoặc tiếp tục tìm kiếm.

### **10\. Related Modules/Services**

* book-service

* catalog-service

* comment-rate-service

## **BP05 – Manage Cart**

### **1\. Process Name** Manage Cart

### **2\. Objective** Cho phép Customer thêm sách vào giỏ hàng và điều chỉnh nội dung giỏ hàng trước khi đặt mua.

### **3\. Actors**

* Customer

* System

### **4\. Trigger** Customer muốn lưu lại sách dự định mua.

### **5\. Preconditions**

* Customer đã đăng nhập.

* Sách được chọn tồn tại trong hệ thống.

### **6\. Main Flow**

1. Customer xem chi tiết một quyển sách.

2. Customer chọn số lượng muốn mua.

3. Customer chọn thêm sách vào giỏ hàng.

4. Hệ thống kiểm tra tính hợp lệ của số lượng.

5. Hệ thống thêm sách vào giỏ hàng của Customer.

6. Customer truy cập giỏ hàng.

7. Hệ thống hiển thị danh sách sách trong giỏ.

8. Customer tăng, giảm hoặc xóa số lượng sách trong giỏ.

9. Hệ thống cập nhật giỏ hàng tương ứng.

### **7\. Alternative Flows**

**AF1. Customer thêm nhiều loại sách vào giỏ**

* Hệ thống cập nhật giỏ hàng theo từng lần thêm mới.

### **8\. Exception Flows**

**EF1. Số lượng yêu cầu vượt quá tồn kho**

* Hệ thống từ chối cập nhật và thông báo số lượng không hợp lệ.

**EF2. Giỏ hàng không có sản phẩm**

* Hệ thống hiển thị trạng thái giỏ hàng trống.

### **9\. Postconditions**

* Giỏ hàng của Customer được cập nhật đúng với lựa chọn mới nhất.

### **10\. Related Modules/Services**

* cart-service

* book-service

* auth-service

## **BP06 – Checkout and Place Order**

### **1\. Process Name** Checkout and Place Order

### **2\. Objective** Cho phép Customer xác nhận giỏ hàng, nhập thông tin nhận hàng và tạo đơn hàng thành công.

### **3\. Actors**

* Customer

* System

### **4\. Trigger**Customer muốn hoàn tất việc mua các sách đã chọn trong giỏ hàng.

### **5\. Preconditions**

* Customer đã đăng nhập.

* Giỏ hàng không trống.

* Sách trong giỏ hàng còn tồn kho.

* Customer có thông tin nhận hàng hợp lệ.

### **6\. Main Flow**

1. Customer truy cập giỏ hàng.

2. Customer kiểm tra lại danh sách sách và số lượng.

3. Customer chọn chức năng checkout.

4. Hệ thống hiển thị màn hình xác nhận đơn hàng.

5. Customer nhập hoặc cập nhật địa chỉ nhận hàng.

6. Customer xác nhận đặt hàng.

7. Hệ thống kiểm tra dữ liệu đơn hàng.

8. Hệ thống tạo đơn hàng mới.

9. Hệ thống mặc định đánh dấu thanh toán thành công.

10. Hệ thống cập nhật tồn kho tương ứng.

11. Hệ thống khởi tạo trạng thái đơn hàng ban đầu.

12. Hệ thống thông báo đặt hàng thành công.

13. Customer có thể xem đơn hàng trong lịch sử mua hàng hoặc theo dõi đơn hàng.

### **7\. Alternative Flows**

**AF1. Customer cập nhật lại thông tin nhận hàng trước khi xác nhận**

* Hệ thống lưu thông tin mới rồi tiếp tục quy trình checkout.

### **8\. Exception Flows**

**EF1. Giỏ hàng trống**

* Hệ thống không cho phép checkout.

**EF2. Sách không đủ tồn kho**

* Hệ thống yêu cầu Customer điều chỉnh giỏ hàng.

**EF3. Thông tin nhận hàng không hợp lệ**

* Hệ thống thông báo lỗi và yêu cầu nhập lại.

### **9\. Postconditions**

* Một đơn hàng mới được tạo thành công.

* Tồn kho được cập nhật.

* Customer có thể theo dõi trạng thái đơn hàng.

### **10\. Business Rules**

* Thanh toán mặc định thành công.

* Không yêu cầu kết nối cổng thanh toán bên ngoài.

* Không hỗ trợ nhiều hình thức giao hàng.

* Chỉ hỗ trợ địa chỉ giao hàng thuộc lãnh thổ đất liền Việt Nam.

### **11\. Related Modules/Services**

* cart-service

* order-service

* ship-service

* book-service

* auth-service

## **BP07 – Track Order and View Purchase History**

### **1\. Process Name** Track Order and View Purchase History

### **2\. Objective** Cho phép Customer xem trạng thái đơn hàng hiện tại và lịch sử mua hàng trước đó.

### **3\. Actors**

* Customer

* System

### **4\. Trigger** Customer muốn kiểm tra tình trạng đơn hàng hoặc xem lại các đơn đã mua.

### **5\. Preconditions**

* Customer đã đăng nhập.

* Customer đã có ít nhất một đơn hàng trong hệ thống.

### **6\. Main Flow**

1. Customer đăng nhập vào hệ thống.

2. Customer chọn chức năng theo dõi đơn hàng hoặc lịch sử mua hàng.

3. Hệ thống truy xuất dữ liệu đơn hàng của Customer.

4. Hệ thống hiển thị danh sách đơn hàng cùng trạng thái tương ứng.

5. Customer chọn một đơn hàng để xem chi tiết.

6. Hệ thống hiển thị thông tin chi tiết đơn hàng và trạng thái hiện tại.

### **7\. Alternative Flows**

**AF1. Customer chỉ xem danh sách đơn hàng**

* Hệ thống giữ ở mức hiển thị danh sách tổng quan.

### **8\. Exception Flows**

**EF1. Customer chưa có đơn hàng nào**

* Hệ thống hiển thị thông báo chưa có lịch sử mua hàng.

### **9\. Postconditions**

* Customer nắm được thông tin lịch sử mua hàng và tình trạng xử lý đơn hàng.

### **10\. Related Modules/Services**

* order-service

* auth-service

## **BP08 – Review Purchased Book**

### **1\. Process Name** Review Purchased Book

### **2\. Objective** Cho phép Customer đánh giá các sách đã mua bằng số sao và bình luận.

### **3\. Actors**

* Customer

* System

### **4\. Trigger** Customer muốn đưa ra nhận xét về một quyển sách đã mua.

### **5\. Preconditions**

* Customer đã đăng nhập.

* Customer đã mua sách.

* Đơn hàng liên quan đã được ghi nhận trong hệ thống.

### **6\. Main Flow**

1. Customer truy cập danh sách đơn hàng hoặc lịch sử mua hàng.

2. Customer chọn sách đã mua muốn đánh giá.

3. Hệ thống hiển thị giao diện đánh giá.

4. Customer nhập số sao và bình luận.

5. Customer xác nhận gửi đánh giá.

6. Hệ thống kiểm tra điều kiện đánh giá.

7. Hệ thống lưu nội dung đánh giá.

8. Hệ thống hiển thị đánh giá trên trang sách.

### **7\. Alternative Flows**

**AF1. Customer chỉ chấm sao mà không bình luận dài**

* Hệ thống vẫn ghi nhận đánh giá hợp lệ.

### **8\. Exception Flows**

**EF1. Customer chưa mua sách đó**

* Hệ thống từ chối tạo đánh giá.

**EF2. Nội dung đánh giá không hợp lệ**

* Hệ thống yêu cầu cập nhật lại nội dung.

### **9\. Postconditions**

* Đánh giá mới của Customer được lưu thành công và liên kết với sách tương ứng.

### **10\. Business Rules**

* Chỉ sách đã mua mới được đánh giá.

### **11\. Related Modules/Services**

* comment-rate-service

* order-service

* auth-service

* book-service

## **BP09 – Manage Books**

### **1\. Process Name**

Manage Books

### **2\. Objective**

Cho phép Admin thêm mới, chỉnh sửa, xóa và tìm kiếm sách trong hệ thống quản trị.

### **3\. Actors**

* Admin

* System

### **4\. Trigger**

Admin cần cập nhật danh sách sách đang kinh doanh.

### **5\. Preconditions**

* Admin đã đăng nhập thành công.

* Hệ thống quản trị đang hoạt động bình thường.

### **6\. Main Flow**

1. Admin đăng nhập vào hệ thống quản trị.

2. Admin truy cập chức năng quản lý sách.

3. Hệ thống hiển thị danh sách sách hiện có.

4. Admin chọn thao tác thêm mới, chỉnh sửa, xóa hoặc tìm kiếm sách.

5. Nếu thêm mới, Admin nhập thông tin sách.

6. Hệ thống kiểm tra tính hợp lệ của dữ liệu.

7. Hệ thống lưu thay đổi.

8. Hệ thống cập nhật danh sách sách.

### **7\. Alternative Flows**

**AF1. Admin tìm kiếm sách theo tên**

* Hệ thống hiển thị các sách phù hợp với từ khóa tìm kiếm.

**AF2. Admin chỉnh sửa sách**

* Hệ thống lưu lại thông tin mới của sách.

**AF3. Admin xóa sách**

* Hệ thống loại bỏ sách khỏi danh mục hiển thị.

### **8\. Exception Flows**

**EF1. Dữ liệu sách không hợp lệ**

* Hệ thống thông báo lỗi và yêu cầu nhập lại.

**EF2. Không tìm thấy sách cần thao tác**

* Hệ thống hiển thị thông báo phù hợp.

### **9\. Postconditions**

* Danh sách sách trên hệ thống phản ánh chính xác thay đổi từ phía Admin.

### **10\. Related Modules/Services**

* book-service

* catalog-service

* manager-service

## **BP10 – Manage Categories**

### **1\. Process Name**

Manage Categories

### **2\. Objective**

Cho phép Admin thêm, sửa, xóa danh mục sách trong hệ thống.

### **3\. Actors**

* Admin

* System

### **4\. Trigger**

Admin muốn tổ chức lại cấu trúc phân loại sách.

### **5\. Preconditions**

* Admin đã đăng nhập vào hệ thống quản trị.

### **6\. Main Flow**

1. Admin truy cập chức năng quản lý danh mục.

2. Hệ thống hiển thị danh sách danh mục hiện có.

3. Admin chọn thêm mới, sửa hoặc xóa danh mục.

4. Admin nhập hoặc cập nhật thông tin danh mục.

5. Hệ thống kiểm tra dữ liệu.

6. Hệ thống lưu thay đổi.

7. Hệ thống hiển thị danh mục sau cập nhật.

### **7\. Alternative Flows**

**AF1. Admin chỉ chỉnh sửa tên danh mục**

* Hệ thống cập nhật trực tiếp thông tin danh mục.

### **8\. Exception Flows**

**EF1. Dữ liệu danh mục không hợp lệ**

* Hệ thống yêu cầu Admin nhập lại.

### **9\. Postconditions**

* Dữ liệu danh mục được cập nhật đúng với thao tác quản trị.

### **10\. Related Modules/Services**

* catalog-service

* manager-service

## **BP11 – Manage Inventory**

### **1\. Process Name**

Manage Inventory

### **2\. Objective**

Cho phép Admin kiểm soát và cập nhật số lượng tồn kho của từng đầu sách.

### **3\. Actors**

* Admin

* System

### **4\. Trigger**

Admin cần cập nhật số lượng tồn kho sau khi nhập dữ liệu sách hoặc theo dõi hoạt động bán hàng.

### **5\. Preconditions**

* Admin đã đăng nhập.

* Sách đã tồn tại trong hệ thống.

### **6\. Main Flow**

1. Admin truy cập chức năng quản lý tồn kho.

2. Hệ thống hiển thị danh sách sách cùng số lượng tồn hiện tại.

3. Admin chọn đầu sách cần cập nhật.

4. Admin nhập số lượng tồn kho mới hoặc điều chỉnh số lượng.

5. Hệ thống kiểm tra tính hợp lệ của dữ liệu.

6. Hệ thống cập nhật tồn kho.

7. Hệ thống hiển thị tồn kho mới.

### **7\. Alternative Flows**

**AF1. Tồn kho được cập nhật gián tiếp sau khi có đơn hàng**

* Hệ thống tự động điều chỉnh tồn kho sau khi checkout thành công.

### **8\. Exception Flows**

**EF1. Số lượng tồn kho không hợp lệ**

* Hệ thống từ chối cập nhật và yêu cầu nhập lại.

### **9\. Postconditions**

* Số lượng tồn kho của từng đầu sách được cập nhật chính xác.

### **10\. Business Rules**

* Tồn kho được quản lý theo đầu sách với số lượng cụ thể.

### **11\. Related Modules/Services**

* book-service

* manager-service

* order-service

## **BP12 – Process Customer Orders**

### **1\. Process Name**

Process Customer Orders

### **2\. Objective**

Cho phép Admin tiếp nhận, xác nhận và cập nhật trạng thái xử lý đơn hàng của Customer.

### **3\. Actors**

* Admin

* Customer

* System

### **4\. Trigger**

Một đơn hàng mới được tạo thành công sau khi Customer checkout.

### **5\. Preconditions**

* Đơn hàng tồn tại trong hệ thống.

* Admin đã đăng nhập.

### **6\. Main Flow**

1. Customer hoàn tất đặt hàng.

2. Hệ thống ghi nhận đơn hàng mới.

3. Admin truy cập chức năng quản lý đơn hàng.

4. Hệ thống hiển thị danh sách đơn hàng.

5. Admin chọn một đơn hàng để xem chi tiết.

6. Admin xác nhận đơn hàng.

7. Hệ thống cập nhật trạng thái sang “đang chuẩn bị”.

8. Khi đơn hàng được bàn giao xử lý, Admin cập nhật trạng thái sang “đang giao”.

9. Khi đơn hàng hoàn tất, Admin cập nhật trạng thái sang “đã giao”.

10. Customer xem trạng thái đơn hàng từ giao diện người dùng.

### **7\. Alternative Flows**

**AF1. Admin chỉ xem đơn hàng mà chưa cập nhật trạng thái**

* Hệ thống giữ nguyên trạng thái hiện tại.

### **8\. Exception Flows**

**EF1. Không tìm thấy đơn hàng**

* Hệ thống hiển thị thông báo lỗi.

**EF2. Cập nhật trạng thái không hợp lệ**

* Hệ thống từ chối thao tác cập nhật.

### **9\. Postconditions**

* Trạng thái đơn hàng được cập nhật chính xác theo tiến trình xử lý.

### **10\. Business Rules**

* Chỉ Admin được quyền cập nhật trạng thái đơn hàng.

* Trạng thái đơn hàng được cập nhật tuần tự theo nghiệp vụ.

### **11\. Related Modules/Services**

* order-service

* ship-service

* manager-service

* auth-service

## **BP13 – View Revenue Reports**

### **1\. Process Name**

View Revenue Reports

### **2\. Objective**

Cho phép Admin theo dõi báo cáo doanh thu của hệ thống để hỗ trợ quản trị và ra quyết định.

### **3\. Actors**

* Admin

* System

### **4\. Trigger**

Admin cần xem số liệu tổng hợp về doanh thu bán sách.

### **5\. Preconditions**

* Admin đã đăng nhập.

* Hệ thống đã có dữ liệu đơn hàng.

### **6\. Main Flow**

1. Admin truy cập chức năng báo cáo doanh thu.

2. Hệ thống truy xuất dữ liệu liên quan đến đơn hàng và doanh thu.

3. Hệ thống tổng hợp dữ liệu.

4. Hệ thống hiển thị báo cáo doanh thu cho Admin.

5. Admin sử dụng dữ liệu để theo dõi tình hình vận hành.

### **7\. Alternative Flows**

**AF1. Admin chỉ xem báo cáo tổng quan**

* Hệ thống hiển thị các chỉ số tổng hợp.

### **8\. Exception Flows**

**EF1. Chưa có dữ liệu doanh thu**

* Hệ thống hiển thị trạng thái chưa có dữ liệu.

### **9\. Postconditions**

* Admin nắm được tình hình doanh thu hiện tại của hệ thống.

### **10\. Related Modules/Services**

* manager-service

* order-service

# **6\. Process Relationship Summary**

Các quy trình trong hệ thống có mối liên hệ logic với nhau như sau:

* **BP01 Register Account** và **BP02 Login** là điều kiện đầu vào cho các nghiệp vụ của Customer và Admin

* **BP03 Browse and Search Books** dẫn tới **BP04 View Book Details**

* **BP04 View Book Details** thường dẫn tới **BP05 Manage Cart**

* **BP05 Manage Cart** là tiền đề của **BP06 Checkout and Place Order**

* Sau khi đặt hàng, Customer sử dụng **BP07 Track Order and View Purchase History**

* Từ lịch sử mua hàng, Customer có thể thực hiện **BP08 Review Purchased Book**

* Về phía quản trị, **BP09 Manage Books**, **BP10 Manage Categories**, **BP11 Manage Inventory** và **BP12 Process Customer Orders** là các nghiệp vụ vận hành lõi

* **BP13 View Revenue Reports** sử dụng dữ liệu sinh ra từ quá trình bán hàng và xử lý đơn hàng
