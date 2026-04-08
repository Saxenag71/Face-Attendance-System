console.log("main.js loaded successfully");

function login(){
 const email = document.getElementById("email").value.trim();
 const password = document.getElementById("password").value.trim();

 if(!email || !password){
   alert("Email and password required");
   return;
 }

 fetch("/login",{
  method:"POST",
  headers:{ "Content-Type":"application/json" },
  body:JSON.stringify({ email, password })
 })
 .then(r=>r.json())
 .then(d=>{
   if(d.token){
     localStorage.setItem("TOKEN", d.token);
     window.location="/dashboard";
   }else{
     alert(d.msg);
   }
 });
}


function checkAuth(){
 if(!localStorage.getItem("TOKEN")){
   window.location="/";
 }
}

function startAddFace(){
 const nameInput = document.getElementById("empName");
 if(!nameInput){
   alert("Employee name input not found");
   return;
 }

 const name = nameInput.value.trim();
 if(!name){
   alert("Employee name required");
   return;
 }

 fetch("/add_face_camera?name="+encodeURIComponent(name),{
  headers:{ Authorization: localStorage.getItem("TOKEN") }
 })
 .then(r=>r.json())
 .then(d=>{
   alert(
     "Saved!\nEmployee ID: " + d.employee_id +
     "\nName: " + d.employee_name
   );
 });
}


function startScan(){
 fetch("/scan_face_camera",{
  headers:{ Authorization: localStorage.getItem("TOKEN") }
 })
 .then(r=>r.json())
 .then(d=>{
   if(d.status==="AUTHORIZED"){
     alert(
       "AUTHORIZED\nEmployee ID: " + d.employee_id +
       "\nName: " + d.employee_name
     );
   }else{
     alert(d.status);
   }
 });
}

function deleteByEmployee(){
 const empInput = document.getElementById("empDel");
 if(!empInput){
   alert("Employee ID input not found");
   return;
 }

 const id = empInput.value.trim();
 if(!id){
   alert("Employee ID required");
   return;
 }

 fetch("/delete_face_by_employee",{
  method:"POST",
  headers:{
    "Content-Type":"application/json",
    Authorization: localStorage.getItem("TOKEN")
  },
  body:JSON.stringify({ employee_id: id })
 })
 .then(r=>r.json())
 .then(d=>alert(d.msg));
}


function logout(){
 localStorage.clear();
 window.location="/";
}
function showRegister(){
 document.getElementById("registerBox").style.display = "block";
}

function registerUser(){
 const name = document.getElementById("regName").value.trim();
 const email = document.getElementById("regEmail").value.trim();
 const password = document.getElementById("regPassword").value.trim();

 if(!name || !email || !password){
   alert("All fields required");
   return;
 }

 fetch("/register",{
  method:"POST",
  headers:{ "Content-Type":"application/json" },
  body:JSON.stringify({ name, email, password })
 })
 .then(r=>r.json())
 .then(d=>{
   alert(d.msg);
   if(d.msg === "Registration Successful"){
     document.getElementById("registerBox").style.display = "none";
   }
 })
 .catch(err=>{
   console.error(err);
   alert("Registration error");
 });
}
