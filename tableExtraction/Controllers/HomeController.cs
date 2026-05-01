using Microsoft.AspNetCore.Mvc;
using System.Diagnostics;
using tableExtraction.Models;
using Microsoft.AspNetCore.Http;
using System.IO;
using System.Threading.Tasks;
using System.Runtime.CompilerServices;
using Microsoft.AspNetCore.Mvc.TagHelpers;
namespace tableExtraction.Controllers
{
    public class HomeController : Controller
    {
        private readonly ILogger<HomeController> _logger;
        private readonly string _uploadFolder = Path.Combine(Directory.GetCurrentDirectory(), "wwwroot/pythonProject/pdfs");
        
    public HomeController(ILogger<HomeController> logger)
        {
            _logger = logger;
            if (!Directory.Exists(_uploadFolder))
            {
                Directory.CreateDirectory(_uploadFolder);
            }
        }
        [HttpPost("upload")]
        public async Task<IActionResult> UploadFiles(List<IFormFile> files)
        {
            var uploadedFiles = new List<string>();

            foreach (var file in files)
            {
                if (file != null && file.Length > 0)
                {
                    var filePath = Path.Combine(_uploadFolder, file.FileName);
                    using (var stream = new FileStream(filePath, FileMode.Create))
                    {
                        await file.CopyToAsync(stream);
                    }
                    uploadedFiles.Add(file.FileName);
                }
            }

            if (uploadedFiles.Count > 0)
            {
                return Ok(new { uploadedFiles });
            }

            return BadRequest("No files were uploaded.");
        }

        [HttpGet("download/{fileName}")]
        public IActionResult DownloadFile(string fileName)
        {
            var filePath = Path.Combine(_uploadFolder, fileName);

            if (System.IO.File.Exists(filePath))
            {
                var fileBytes = System.IO.File.ReadAllBytes(filePath);
                return File(fileBytes, "application/octet-stream", fileName);
            }

            return NotFound();
        }
        [HttpPost("filename")]
        public void DeleteFile(string filename)
        {
            string filePath = System.IO.Path.Combine(_uploadFolder,filename);
            if (System.IO.File.Exists(filePath))
            {
                try
                {
                    System.IO.File.Delete(filePath);
                }
                catch(Exception ex)
                {
                    Console.WriteLine("Hello, World!");
                }
            }
        }
        public IActionResult Index()
        { 
            return View();
        }

        [HttpPost("runPython")]
        public List<string> runPythonScript()
        {
            string inputPath = @"wwwroot\pythonProject\pdfs";
            string[] test=Directory.GetFiles(inputPath);
            if (test.Length < 1)
            {
                return ["0"];
            }
            Process process = new Process();
            process.StartInfo.FileName = "cmd.exe";
            process.StartInfo.Arguments = @"/c wwwroot\pythonProject\.venv\Scripts\python.exe wwwroot\pythonProject\main.py";
            process.Start();
            process.WaitForExit();
            string resultPath = @"wwwroot\pythonProject\result1";
            string[] files=Directory.GetFiles(resultPath);
            List<string> dataResult = new List<string>();
            foreach (string file in files)
            {
                FileInfo fileInfo = new FileInfo(file);
                string size=fileInfo.Length.ToString()+"b";
                if (fileInfo.Length > 1048576)
                {
                    size = (fileInfo.Length / 1048576).ToString() + "Mb";
                }
                if (fileInfo.Length > 1024)
                {
                    size= (fileInfo.Length/1024).ToString()+"Kb";
                }
                string d="";
                d+= Path.GetFileName(file)+";";
                d+=file+";";
                d+=size;
                dataResult.Add(d);
            }
            return dataResult;
        }

        public IActionResult DownloadResult(string fileName)
        {
            Console.WriteLine("50");
            ViewBag.FileName = fileName;
            // Specify the path to the files directory
            string filePath = @"wwwroot\pythonProject\result1\" + fileName;

            // Ensure the file exists
            if (System.IO.File.Exists(filePath))
            {
                byte[] fileBytes = System.IO.File.ReadAllBytes(filePath);
                return File(fileBytes, "application/octet-stream", fileName);
            }
            else
            {
                return NotFound("File not found.");
            }
        }

        [ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
        public IActionResult Error()
        {
            return View(new ErrorViewModel { RequestId = Activity.Current?.Id ?? HttpContext.TraceIdentifier });
        }
    }
}
